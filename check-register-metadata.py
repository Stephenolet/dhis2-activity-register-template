"""Check a register metadata file before anyone imports it into DHIS2."""
import json
import re
import sys
from pathlib import Path

UID = re.compile(r"^[A-Za-z][A-Za-z0-9]{10}$")
VALUE_TYPES = {"TEXT", "LONG_TEXT", "INTEGER_ZERO_OR_POSITIVE", "NUMBER", "DATE", "TIME", "COORDINATE"}


def references(node):
    """Yield every id used as a reference inside an object."""
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, dict) and set(value) == {"id"}:
                yield key, value["id"]
            else:
                yield from references(value)
    elif isinstance(node, list):
        for item in node:
            if isinstance(item, dict) and set(item) == {"id"}:
                yield "list", item["id"]
            else:
                yield from references(item)


def check(meta):
    problems, warnings, defined = [], [], {}
    for kind, objects in meta.items():
        names, codes = set(), set()
        for obj in objects:
            uid = obj.get("id", "")
            if not UID.match(uid):
                problems.append(f"{kind}: '{uid}' is not a valid UID")
            if uid in defined:
                problems.append(f"{kind}: UID {uid} is used twice")
            defined[uid] = kind
            if len(obj.get("shortName", "")) > 50:
                problems.append(f"{kind}: short name longer than 50 characters: {obj['shortName']}")
            if len(obj.get("code", "")) > 50:
                problems.append(f"{kind}: code longer than 50 characters: {obj['code']}")
            if kind == "options":
                continue
            for field, seen in (("name", names), ("code", codes)):
                value = obj.get(field)
                if value and value in seen:
                    problems.append(f"{kind}: duplicate {field} '{value}'")
                seen.add(value)
    short = [o["shortName"] for o in meta.get("dataElements", [])]
    for value in sorted({s for s in short if short.count(s) > 1}):
        problems.append(f"dataElements: duplicate short name '{value}'")
    for option_set in meta.get("optionSets", []):
        codes = [o["code"] for o in meta["options"] if o["optionSet"]["id"] == option_set["id"]]
        if len(codes) != len(set(codes)):
            problems.append(f"optionSets: duplicate option codes in '{option_set['name']}'")
    for element in meta.get("dataElements", []):
        if element["valueType"] not in VALUE_TYPES:
            problems.append(f"dataElements: unexpected value type {element['valueType']} in {element['code']}")
    unit_refs = {u["id"] for p in meta.get("programs", []) for u in p["organisationUnits"]}
    for kind, objects in meta.items():
        for obj in objects:
            for _, target in references({k: v for k, v in obj.items() if k != "id"}):
                if target not in defined:
                    if target in unit_refs and "organisationUnits" not in meta:
                        warnings.append(target)
                    else:
                        problems.append(f"{kind}: {obj.get('name')} refers to {target}, which is not in the file")
    return problems, sorted(set(warnings))


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "outputs/register-metadata.json")
    problems, warnings = check(json.loads(path.read_text(encoding="utf-8")))
    if warnings:
        print(f"Note: {len(warnings)} organisation units are not in the file and must already exist on the server.")
    for problem in problems:
        print("PROBLEM", problem)
    print("Failed." if problems else "All checks passed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
