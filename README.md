# DHIS2 Activity and Training Register Template

Indicator reports say how many people a programme reached. They rarely say which training, visit or distribution produced the number, or whether anyone kept the attendance sheet. This template adds that layer: a DHIS2 event programme with one record per activity, linked to indicator codes, evidence and supervisor verification. It runs beside the indicator reporting form and does not replace it.

The design was rebuilt from humanitarian monitoring work. Sites, sectors, indicator codes and activity records here are generic or fictional.

## Contents

| File | What it is |
| --- | --- |
| `config/data-elements.csv` | 59 data elements in seven sections, with value types, option sets and compulsory flags |
| `config/option-sets.csv` | Nine option sets |
| `config/org-units.csv` | A fictional organisation unit tree |
| `build-register-metadata.py` | Builds the DHIS2 metadata file from the three CSV files |
| `check-register-metadata.py` | Checks UIDs, lengths, duplicates and broken references before import |
| `make-synthetic-activities.py` | Creates 61 fictional activity records with planted problems |
| `check-activities.py` | Flags data quality problems and writes the tables behind the dashboards |
| `docs/register-guide.md` | Recording rules, verification, access and import steps |
| `docs/dashboard-plan.md` | Six dashboard pages and the question each one answers |
| `docs/household-tracking-sop.md` | Procedure for using QR cards and DHIS2 Tracker to record household support |

## Run the demo

Python 3.9 or later, with no extra packages:

```
python build-register-metadata.py
python check-register-metadata.py
python make-synthetic-activities.py
python check-activities.py --today 2030-04-15
```

Results go to `outputs/`. The check flags ten problems in the fictional records, including a total that does not match its groups, an activity verified without evidence and a possible duplicate.

## Adapt it

1. Replace the sectors, indicator codes and organisation units in `config/` with your own.
2. Choose a short prefix, for example `python build-register-metadata.py --prefix XYZ --name "XYZ Activity Register"`. UIDs are derived from the prefix and codes, so running the script again gives the same UIDs and an import updates the register instead of duplicating it.
3. If your server already has organisation units, the generated UIDs will not match them. Use `--without-org-units` and replace the UIDs in the programme's `organisationUnits` list with the ones on your server.
4. Follow the import steps in `docs/register-guide.md`.

## Limits

The scripts never connect to a server. The metadata file passes the checks in this repository, but it has not been imported into a live DHIS2 instance in this form. Run the DHIS2 import as a dry run on a test server first, because required fields differ between versions.

## Related repositories

`household-registry-qr-demo` prepares the household IDs and cards used in the tracking procedure. `indicator-system-operations-guide` covers the indicator reporting side.

## Licence and citation

Released under the MIT License. Citation details are in `CITATION.cff`.
