"""Build the DHIS2 metadata file for an activity and training register.

Reads the three CSV files in config/ and writes a metadata JSON file plus a
code-to-UID map. Nothing is sent to a server: the script has no network code.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
CHARS = LETTERS + "0123456789"


def read_csv(name):
    with open(HERE / "config" / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def make_uid(prefix, kind, key):
    """Return a repeatable 11-character DHIS2 UID (first character a letter)."""
    digest = hashlib.sha256(f"{prefix}|{kind}|{key}".encode("utf-8")).digest()
    return LETTERS[digest[0] % len(LETTERS)] + "".join(CHARS[b % len(CHARS)] for b in digest[1:11])


def make_code(*parts):
    text = "_".join(parts).upper()
    cleaned = "".join(ch if ch.isalnum() else "_" for ch in text)
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_")


def build(prefix, name, include_org_units=True):
    elements, options, units = (read_csv(f) for f in ("data-elements.csv", "option-sets.csv", "org-units.csv"))
    uid = lambda kind, key: make_uid(prefix, kind, key)
    meta = {"options": [], "optionSets": [], "dataElements": [], "programs": [],
            "programStages": [], "programStageSections": []}

    grouped = {}
    for row in options:
        grouped.setdefault(row["option_set"], []).append(row["option"])
    for set_name, values in grouped.items():
        set_id = uid("optionSet", set_name)
        refs = []
        for order, value in enumerate(values, 1):
            option_id = uid("option", f"{set_name}|{value}")
            refs.append({"id": option_id})
            meta["options"].append({"id": option_id, "name": value, "code": make_code(value),
                                    "sortOrder": order, "optionSet": {"id": set_id}})
        meta["optionSets"].append({"id": set_id, "name": f"{prefix} {set_name}",
                                   "code": make_code(prefix, set_name), "valueType": "TEXT", "options": refs})

    program_id, stage_id = uid("program", "register"), uid("programStage", "record")
    stage_elements, sections = [], {}
    for order, row in enumerate(elements, 1):
        element_id = uid("dataElement", row["code"])
        element = {"id": element_id, "name": f"{prefix} {row['name']}", "formName": row["name"],
                   "shortName": f"{prefix} {row['name']}"[:50], "code": make_code(prefix, row["code"]),
                   "valueType": row["value_type"], "domainType": "TRACKER",
                   "aggregationType": "SUM" if row["value_type"].startswith("INTEGER") else "NONE"}
        if row["option_set"]:
            element["optionSet"] = {"id": uid("optionSet", row["option_set"])}
        meta["dataElements"].append(element)
        stage_elements.append({"id": uid("programStageDataElement", row["code"]),
                               "programStage": {"id": stage_id}, "dataElement": {"id": element_id},
                               "sortOrder": order, "compulsory": row["compulsory"] == "yes"})
        sections.setdefault(row["section"], []).append({"id": element_id})

    section_refs = []
    for order, (section, refs) in enumerate(sections.items(), 1):
        section_id = uid("programStageSection", section)
        section_refs.append({"id": section_id})
        meta["programStageSections"].append({"id": section_id, "name": section, "sortOrder": order,
                                             "programStage": {"id": stage_id}, "dataElements": refs})

    parents = {row["parent"] for row in units if row["parent"]}
    leaves = [{"id": uid("organisationUnit", r["code"])} for r in units if r["code"] not in parents]
    if include_org_units:
        meta["organisationUnits"] = []
        for row in units:
            unit = {"id": uid("organisationUnit", row["code"]), "name": row["name"], "shortName": row["name"][:50],
                    "code": row["code"], "openingDate": "2020-01-01"}
            if row["parent"]:
                unit["parent"] = {"id": uid("organisationUnit", row["parent"])}
            meta["organisationUnits"].append(unit)

    meta["programs"].append({"id": program_id, "name": name, "shortName": name[:50],
                             "code": make_code(prefix, "register"), "programType": "WITHOUT_REGISTRATION",
                             "organisationUnits": leaves, "programStages": [{"id": stage_id}]})
    meta["programStages"].append({"id": stage_id, "name": "Activity record", "program": {"id": program_id},
                                  "sortOrder": 1, "programStageDataElements": stage_elements,
                                  "programStageSections": section_refs})
    uid_map = [("program", "register", program_id), ("programStage", "record", stage_id)]
    uid_map += [("dataElement", r["code"], uid("dataElement", r["code"])) for r in elements]
    uid_map += [("optionSet", s, uid("optionSet", s)) for s in grouped]
    uid_map += [("organisationUnit", r["code"], uid("organisationUnit", r["code"])) for r in units]
    return meta, uid_map


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", default="ACT", help="short prefix for names and codes")
    parser.add_argument("--name", default="Activity and Training Register")
    parser.add_argument("--without-org-units", action="store_true",
                        help="leave the organisation units out of the file; the programme still refers to them")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    meta, uid_map = build(args.prefix, args.name, not args.without_org_units)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "register-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    with open(out / "uid-map.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["type", "code", "uid"])
        writer.writerows(uid_map)
    print(f"Wrote {out / 'register-metadata.json'}: {len(meta['dataElements'])} data elements, "
          f"{len(meta['optionSets'])} option sets, {len(meta['options'])} options")


if __name__ == "__main__":
    main()
