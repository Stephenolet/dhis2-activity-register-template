"""Check an activity export and write the tables behind the dashboard pages."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

GROUPS = ["girls", "boys", "women", "men"]


def number(value):
    return int(float(value)) if str(value).strip() else 0


def parse_date(value):
    return date.fromisoformat(value) if value else None


def flags_for(row, today):
    found = []
    groups = sum(number(row[g]) for g in GROUPS)
    disability = sum(number(row[g + "_disability"]) for g in GROUPS)
    if number(row["participants_total"]) != groups:
        found.append(f"total is {row['participants_total']} but the groups add to {groups}")
    if number(row["disability_total"]) != disability:
        found.append(f"disability total is {row['disability_total']} but the groups add to {disability}")
    for group in GROUPS:
        if number(row[group + "_disability"]) > number(row[group]):
            found.append(f"more {group} with a disability than {group}")
    if row["invited"] and number(row["attended"]) > number(row["invited"]):
        found.append("more attended than were invited")
    if row["contribution_type"] == "Direct output" and not row["primary_indicator"]:
        found.append("direct output without an indicator code")
    evidence = [row["attendance_sheet"], row["activity_report"], row["distribution_list"]]
    if row["verification_status"] == "Verified":
        if "Yes" not in evidence:
            found.append("verified without evidence")
        if row["activity_type"] == "Distribution" and row["distribution_list"] != "Yes":
            found.append("distribution verified without a distribution list")
        verified_on = parse_date(row["verification_date"])
        if verified_on is None or verified_on < date.fromisoformat(row["event_date"]):
            found.append("verification date missing or before the activity")
    if row["follow_up_required"] == "Yes" and row["follow_up_status"] not in ("Completed", "Cancelled"):
        due = parse_date(row["follow_up_due"])
        if due is None or due < today:
            found.append("follow-up overdue or without a due date")
    return found


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/synthetic-activities.csv")
    parser.add_argument("--output", default="outputs")
    parser.add_argument("--today", default=date.today().isoformat(), help="YYYY-MM-DD, used for overdue follow-up")
    args = parser.parse_args()
    today = date.fromisoformat(args.today)
    with open(args.input, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    seen, flagged = {}, []
    duplicates = set()
    for row in rows:
        key = (row["event_date"], row["org_unit"], row["activity_type"], row["activity_title"].strip().lower())
        found = flags_for(row, today)
        if key in seen:
            found.append(f"possible duplicate of {seen[key]}")
            duplicates.add(row["event_id"])
        else:
            seen[key] = row["event_id"]
        flagged += [(row["event_id"], row["org_unit"], text) for text in found]

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    write(out / "data-quality-flags.csv", ["event_id", "org_unit", "problem"], flagged)

    kept = [r for r in rows if r["event_id"] not in duplicates]
    overview = Counter((r["org_unit"], r["activity_type"], r["event_date"][:7]) for r in kept)
    write(out / "activity-overview.csv", ["org_unit", "activity_type", "month", "activities"],
          [(*k, v) for k, v in sorted(overview.items())])

    links = defaultdict(lambda: [0, 0, 0])
    for r in kept:
        code = r["primary_indicator"] or "No indicator"
        links[code][0] += 1
        links[code][1] += r["verification_status"] == "Verified"
        if r["verification_status"] == "Verified":
            links[code][2] += number(r["output_count"])
    write(out / "indicator-links.csv", ["indicator", "activities", "verified_activities", "contacts_in_verified_activities"],
          [(k, *v) for k, v in sorted(links.items())])

    training = [r for r in kept if r["activity_type"] == "Training"]
    write(out / "training-summary.csv", ["event_id", "attended", "women", "men", "pre_test_mean", "post_test_mean", "change"],
          [(r["event_id"], r["attended"], r["women"], r["men"], r["pre_test_mean"], r["post_test_mean"],
            number(r["post_test_mean"]) - number(r["pre_test_mean"]) if r["pre_test_mean"] and r["post_test_mean"] else "")
           for r in training])
    print(f"{len(rows)} records, {len(duplicates)} possible duplicate left out of the tables, {len(flagged)} problems flagged")


if __name__ == "__main__":
    main()
