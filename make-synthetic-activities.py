"""Create a fictional activity export with a few planted data quality problems."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
random.seed(2026)
START = date(2030, 1, 7)
TYPES = ["Training", "Awareness session", "Community dialogue", "Monitoring visit", "Distribution",
         "Coordination meeting"]
SECTORS = ["Community-based protection", "Gender-based violence prevention", "Child protection", "Cash assistance"]
GROUPS = ["girls", "boys", "women", "men"]
FIELDS = (["event_id", "event_date", "org_unit", "activity_title", "activity_type", "sector", "contribution_type",
           "primary_indicator", "output_count", "invited", "attended"] + GROUPS +
          [g + "_disability" for g in GROUPS] +
          ["participants_total", "disability_total", "pre_test_done", "post_test_done", "pre_test_mean",
           "post_test_mean", "attendance_sheet", "activity_report", "distribution_list", "verification_status",
           "verification_date", "follow_up_required", "follow_up_due", "follow_up_status"])


def make_row(number):
    kind = random.choice(TYPES)
    day = START + timedelta(days=random.randrange(0, 84))
    training, meeting = kind == "Training", kind == "Coordination meeting"
    counts = {g: (0 if (training or meeting) and g in ("girls", "boys") else random.randrange(2, 16)) for g in GROUPS}
    disability = {g + "_disability": min(counts[g], random.choice([0, 0, 1, 2])) for g in GROUPS}
    total = sum(counts.values())
    status = random.choices(["Verified", "Pending", "Needs correction"], [6, 3, 1])[0]
    follow = random.random() < 0.2
    row = {"event_id": f"DEMO-{number:03d}", "event_date": day, "org_unit": random.choice(
               ["SITE_A_Z1", "SITE_A_Z2", "SITE_B_Z1", "SITE_C_Z1"]),
           "activity_title": f"Demo {kind.lower()} {number}", "activity_type": kind, "sector": random.choice(SECTORS),
           "contribution_type": "Coordination activity" if meeting else "Direct output",
           "primary_indicator": "" if meeting else f"IND-0{random.randrange(1, 9)}",
           "output_count": 0 if meeting else total, "invited": total + random.randrange(0, 6), "attended": total,
           **counts, **disability, "participants_total": total, "disability_total": sum(disability.values()),
           "pre_test_done": "Yes" if training else "", "post_test_done": "Yes" if training else "",
           "pre_test_mean": random.randrange(40, 62) if training else "",
           "post_test_mean": random.randrange(68, 90) if training else "",
           "attendance_sheet": "Yes", "activity_report": "Yes",
           "distribution_list": "Yes" if kind == "Distribution" else "",
           "verification_status": status, "verification_date": day + timedelta(days=5) if status == "Verified" else "",
           "follow_up_required": "Yes" if follow else "No",
           "follow_up_due": day + timedelta(days=14) if follow else "",
           "follow_up_status": random.choice(["Completed", "In progress"]) if follow else ""}
    return row


def plant(rows):
    """Change eight records and add one duplicate, so that the main rules have something to find."""
    rows[3]["participants_total"] += 7
    rows[9]["disability_total"] += 1
    rows[14].update(attended=rows[14]["invited"] + 4)
    rows[20].update(verification_status="Verified", verification_date=rows[20]["event_date"] + timedelta(days=3),
                    attendance_sheet="No", activity_report="No", distribution_list="No")
    rows[27].update(contribution_type="Direct output", primary_indicator="")
    rows[33].update(verification_status="Verified", verification_date=rows[33]["event_date"] - timedelta(days=2))
    rows[41].update(follow_up_required="Yes", follow_up_status="In progress",
                    follow_up_due=START + timedelta(days=20))
    rows[50]["women_disability"] = rows[50]["women"] + 2
    rows[50]["disability_total"] = sum(rows[50][g + "_disability"] for g in GROUPS)
    copy = dict(rows[55], event_id="DEMO-061")
    return rows + [copy]


def main():
    rows = plant([make_row(n) for n in range(1, 61)])
    (HERE / "data").mkdir(exist_ok=True)
    with open(HERE / "data" / "synthetic-activities.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote data/synthetic-activities.csv with {len(rows)} fictional activities")


if __name__ == "__main__":
    main()
