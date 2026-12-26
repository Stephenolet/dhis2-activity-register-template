# Register guide

## 1. Why an event programme

A training, a visit and a distribution each happen once, on a date, in a place. DHIS2 event programmes without registration fit that pattern. Tracker is the better choice only when the same person or household has to be followed over time, as in `household-tracking-sop.md`.

| Tool | Records | Answers |
| --- | --- | --- |
| Indicator reporting form | Official weekly or monthly figures | What was achieved? |
| Activity register | One event per activity | What was done, where, by whom, with what evidence? |
| Household tracker | One record per household | What did this household receive? |

## 2. What counts as one record

Create one event for each training, session, visit, distribution, assessment or meeting. A three-day training is one event with three sessions. The same topic delivered at two sites is two events.

## 3. Recording rules

1. **Link to an indicator.** Give each activity a primary indicator code. Coordination and support activities may leave it blank, with the contribution type set to match.
2. **Count people once within the activity.** Girls, boys, women and men must add up to the total. People with a disability are a subset of each group.
3. **Do not add activities together to get people reached.** Someone who attends two sessions appears twice. Sums across activities are contacts. Official figures come from the indicator form after review by the monitoring team.
4. **Use roles or staff codes, not names,** for the responsible person, facilitator and verifier.
5. **Leave sensitive details out.** Do not enter survivors' names, case numbers or incident details, and do not record a venue that could identify a survivor service or safe space. Case information belongs in the case management system.
6. **Keep evidence files elsewhere.** Enter a file reference only. Attendance sheets hold names and signatures, so store them in a restricted folder. Take photographs only with consent.

## 4. Verification

| Status | Meaning | Who sets it |
| --- | --- | --- |
| Pending | Entered, not yet checked | Default for the person entering data |
| Verified | Evidence seen and figures agree with it | Supervisor |
| Needs correction | Error found; returned with a comment | Supervisor |
| Rejected | The activity did not take place or cannot be supported | Supervisor |
| Duplicate | Already recorded in another event | Supervisor or monitoring team |

The supervisor who verifies a record should not be the person who entered it. Minimum evidence:

| Activity type | Evidence to see before verifying |
| --- | --- |
| Training | Attendance sheet and activity report; test results if tests were held |
| Awareness session or dialogue | Attendance or headcount sheet and activity report |
| Distribution | Signed distribution list and activity report |
| Monitoring or supervision visit | Visit report or completed checklist |
| Coordination meeting | Minutes |

`check-activities.py` applies the first layer of these rules: it flags any verified activity without a sheet, report or list, and any verified distribution without a distribution list.

## 5. Access

| Role | Data capture | View |
| --- | --- | --- |
| Field staff | Assigned zones | Assigned zones |
| Site supervisor | Assigned site, verification fields | Assigned site |
| Monitoring team | All sites | All sites |
| Programme managers | None | Dashboards for all sites |

DHIS2 does not lock single fields inside a stage by role. If you need to stop field staff from setting the verification status, use a program rule or put verification in a separate step.

## 6. Import steps

1. Edit the files in `config/`, build the metadata, and run the check.
2. Back up the test server.
3. In the Import/Export app, choose metadata import, select `outputs/register-metadata.json`, and run it as a **dry run**.
4. Fix any reported conflict in `config/` and rebuild. Do not edit the JSON by hand, or the next build will undo your change.
5. Import on the test server. Set sharing on the programme and its stage so that only the right user groups can capture and view data.
6. Enter five test events covering a training, a distribution, a meeting, a correction and a rejection. Confirm that they appear in the dashboards.
7. Repeat on the production server, then delete the test events there if any were created.
