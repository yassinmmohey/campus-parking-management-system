# Manual test guide and presentation

Use only fictional records. Start the site as in the [README](../README.md). Open [the site](http://127.0.0.1:5000) in separate browser profiles or a normal and a private window. Tabs in one profile share a login. Use Sign out to switch users. All times below use Cairo local time and a 24-hour clock.

| Role | University ID | Demo password |
|---|---|---|
| Parking administrator | A1 | `Admin#2026a` |
| Security officer | O1 | `Officer#2026a` |
| Security officer | O2 | `Officer#2026b` |
| Student | S100 | `Student#2026a` |
| Student | S101 | `Student#2026b` |
| Employee and visitor host | E200 | `Employee#2026a` |
| Student with a temporary password | S102 | `Temp#12345` |

## Prepare the run

1. Start with a fresh demo. To repeat an independent scenario, stop the server with Ctrl+C, run `python scripts/reset_demo.py`, type RESET, then run `python run.py`. This replaces all previous demo records and makes a local backup. Only use it on disposable data.
2. Use **Go back** after an expected error. The browser may clear a selected file, so attach it again. The administrator and officer use separate accounts.
3. Run M4, M5, M7, M9, M10, M11 and M12 in order. Run M15 step 1 before the cancellation in M13. Save deactivation, revocation and lockout for independent runs. Use the real IDs displayed on screen. ID examples such as P1 in the test suite are fixed test fixtures.
4. Check P or F on every row you try. The page names are the English labels in the navigation bar. For direct paths, keep the local host and port in the address bar and replace just the part after 5000.

## M1 · FR1 · Sign in, lockout and password change

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 1.1 | Sign in as S100. Open /admin/accounts in the address bar. | The overview is for a student. The restricted URL returns 403. | ☐ / ☐ |
| 1.2 | Sign out. Try UNKNOWN with x, then S101 with x five times. Note the fifth failure time. | The same generic message appears for wrong ID and wrong password. The fifth failure locks S101. | ☐ / ☐ |
| 1.3 | Retry with the correct S101 password after 10 minutes and after 16 minutes. Continue the other tests during the wait. | The first retry is refused. The second succeeds. | ☐ / ☐ |
| 1.4 | Sign in as S102. Open /spaces. Try weak, then Newpass9 as the new password. | The change screen intercepts access until the new password satisfies the rule. | ☐ / ☐ |

## M2 · FR2 · Eligible accounts and deactivation

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 2.1 | A1 → Accounts. Enter S103, leave role and password at defaults, click Create account. | One student account is created. A temporary password appears once. Save it privately for this test. | ☐ / ☐ |
| 2.2 | Try S103 again, then X999. | Duplicate and ineligible IDs have distinct errors. | ☐ / ☐ |
| 2.3 | After M5, in a separate resettable run, find S100. Enter Left campus as the reason. Click Deactivate → Confirm. | Login is blocked and Permits shows account deactivated. Re-seed before continuing if needed. | ☐ / ☐ |

## M3 · FR3 · Semester, roster, gates, zones and spaces

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 3.1 | A1 → Setup. Enter 2035-01-10 and 2035-01-10, then change end to 2035-01-09. Click Add semester each time. | Each attempt fails with an end-date message. Choose another unused year if necessary. | ☐ / ☐ |
| 3.2 | Change end to 2035-06-30. Add the semester, then try the same range again. | One saved semester. Overlap refused. | ☐ / ☐ |
| 3.3 | Download sample CSV. Select the new semester and file. Click Replace list. Repeat with a copy missing the role column, then with a duplicate S100 row. | The valid roster saves. Both invalid versions fail without replacing it. The active term remains unchanged. | ☐ / ☐ |
| 3.4 | Enter gate G3, location West. Click Register gate twice. | First succeeds. Duplicate refused. | ☐ / ☐ |
| 3.5 | Create general zone ZC named West. Add single space ZC-001 twice. In Bulk create spaces select ZC, prefix W- and count 3. | Duplicate rejected. O1 → Update spaces → ZC lists the original and W-001 through W-003. | ☐ / ☐ |

## M4 · FR4 · Submit vehicle evidence

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 4.1 | S100 → Register vehicle. Leave the prefilled ID and name. Use contact 555123, plate ABC-1234, make Toyota, colour Blue. Choose docs/screenshots/login.png. Click Submit registration. | ABC1234 shows Pending. No permit exists yet. | ☐ / ☐ |
| 4.2 | Try ABC 1234 again. Try a fresh plate with a blank colour, a 6 MB PDF, then a DOCX renamed proof.pdf. | The duplicate, missing field, size and format cases are refused. Reselect evidence after each attempt. | ☐ / ☐ |
| 4.3 | After M5 has approved two applications, try a third plate C333. | The two-vehicle limit blocks the application. | ☐ / ☐ |

## M5 · FR5 · Review and issue a digital permit

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 5.1 | A1 → Registrations → Open registration. Check name and eligibility. Click Download evidence. Open the file locally. Click Approve. | The first approval displays a new permit ID. Refresh S100 → My vehicles. Copy that ID. | ☐ / ☐ |
| 5.2 | S100 submits B222 as in M4. A1 opens the new item, enters Blurred proof and clicks Reject. Refresh My vehicles. | The driver sees the reason. No permit is added. | ☐ / ☐ |
| 5.3 | Resubmit B222 with evidence and approve it. | Both vehicles show Approved. The administrator sees move guidance and only one permit exists. | ☐ / ☐ |

## M6 · FR6 · View, expire and revoke permits

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 6.1 | S100 → My vehicles → Permit history. Open the active ID. | ID, type, plate, start, expiry and status are visible. Semester expiry is at 23:59. | ☐ / ☐ |
| 6.2 | A1 → Simulator. Enter G1, the active plate and ID, and the exact expiry date at 23:59:00. Click Check entry. | DENY with not started or expired. A simulated future check does not change the actual clock. | ☐ / ☐ |
| 6.3 | In a separate run after M7, A1 → Permits. Type Lost permit. Click Revoke → Confirm. Retry the same ID at current time. | The reason and revoked status are visible. The simulator denies the credential. | ☐ / ☐ |

## M7 · FR7 · Transfer an active permit

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 7.1 | With one approved plate only, S100 → My vehicles → Request move. | Two approved vehicles are required. | ☐ / ☐ |
| 7.2 | After M5, click Request move twice. A1 → Moves → Reject. | A duplicate pending move is refused. Rejection leaves the original permit active. | ☐ / ☐ |
| 7.3 | Request again. A1 → Moves → Approve. Refresh S100. | B222 has a new permit with unchanged expiry. Old permit shows vehicle change. Use B222 and the new ID from here on. | ☐ / ☐ |

## M8 · FR8 · Officer observations and live zone totals

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 8.1 | S100 → Availability. Keep that window visible. O1 → Update spaces → ZA. Choose a free tile and select occupied. Click Confirm update. | Within five seconds the free count falls by one. Last change reflects campus time. | ☐ / ☐ |
| 8.2 | Set two more free tiles to restricted and closed. Sign in as O2 and return the first tile to free. | The total first drops by two and then rises by one. The later officer is in Audit log. | ☐ / ☐ |
| 8.3 | Type UNKNOWN in Space ID and confirm. For a full-zone check, create a general zone in Setup and leave it empty. | Unknown space refused. The empty zone displays FULL. | ☐ / ☐ |

## M9 · FR9 · Request, review and share visitor passes

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 9.1 | E200 → Visitor passes → Request visitor pass. Enter Nadia, 555400, V123, Seminar and tomorrow at 10:00. Click Submit request. | Pending with a request ID. A pending request gives no entry. | ☐ / ☐ |
| 9.2 | A1 → Visitors → Approve. E200 refreshes and clicks Copy pass details. | A new V- ID, V123 and tomorrow 10:00 to 18:00 appear. Save these for M10. | ☐ / ☐ |
| 9.3 | Try yesterday, then 15 days from today, then an empty guest contact. | Each fails for the relevant reason. For exact 14-day equality see AT09 with a frozen clock. | ☐ / ☐ |
| 9.4 | Request V124 and V125 for tomorrow, then V126. In Visitors reject V124 with Wrong date. | The fourth open pass fails. Wrong date is visible to E200 and the rejected request cannot enter. | ☐ / ☐ |

## M10 · FR10 · Gate decision and refusal log

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 10.1 | O1 → Simulator. Enter G1, V123 and the approved pass ID. For tomorrow test 09:59, 10:00, 17:59 and 18:00, setting seconds to 00. Click Check entry each time. | DENY, ALLOW, ALLOW, DENY. The first and last show not started or expired. | ☐ / ☐ |
| 10.2 | Use gate G9 with plate BAD, then G1 with BAD. Try G1 and V124 using its rejected request ID. | The first reasons are unregistered gate ID, ID and plate do not match, then pending or rejected. | ☐ / ☐ |
| 10.3 | Open Gate log, Crossings and Availability. Then run one current-time check for the active B222 permit before M11. | Each decision is logged. No crossing or occupancy change occurs. The valid permit is allowed if capacity is available. | ☐ / ☐ |

## M11 · FR11 · Confirm crossings and flag anomalies

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 11.1 | O1 → Crossings → Record crossing. Enter M1, B222, G1, entry and current time after M10. Repeat M1. | The first record is confirmed. The repeat is acknowledged as a duplicate, leaving one M1. | ☐ / ☐ |
| 11.2 | Record M2 as exit for B222. Record M3 as entry for NEW3, then M4 as exit for NEW4. Choose Needs review only. | M2 is recorded. M3 and M4 appear with review flags. | ☐ / ☐ |
| 11.3 | After M12 enter M5 as an exit for the suspended vehicle. | Exit is recorded even during suspension. An unmatched exit is flagged. | ☐ / ☐ |

## M12 · FR12 · Calculate fines and apply suspensions

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 12.1 | O1 → Record violation. Use B222, current time and North. Check Outside a marked space and Blocking an entrance or emergency route. Click Record violation. | One new incident ID shows Unpaid, EGP 300. The two amounts are not added. | ☐ / ☐ |
| 12.2 | Repeat twice, using ABC1234 for the second incident. Open S100 → My fines and retry the B222 permit in Simulator. | Three active violations total EGP 900. A seven-day block starts on recording the third. Both plates are covered. Entry denied for suspended. | ☐ / ☐ |
| 12.3 | Try tomorrow as incident time, empty location and no categories separately. Record one valid incident for NEW3. | Invalid attempts fail. The unregistered fine appears under NEW3 only. | ☐ / ☐ |
| 12.4 | In a separate alternative, record a fourth incident against B222. Check suspension dates and cancel just the fourth. | The fourth adds EGP 300 without extending the block. A count of three keeps it active. | ☐ / ☐ |

## M13 · FR13 · Cancel mistakes and recount

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 13.1 | With exactly three active incidents, pay one using M15 step 1. A1 → Violations. Find a different unpaid incident. Enter Duplicate entry. Click Cancel violation → Confirm. | The incident remains visible as Cancelled. The balance drops by EGP 300. With two active incidents the block ends immediately. | ☐ / ☐ |
| 13.2 | Check the paid record. Try another valid violation for the same owner in this semester. | Paid records have no cancel action. Returning to three does not start another block. | ☐ / ☐ |

## M14 · FR14 · View personal and visitor balances

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 14.1 | S100 → My fines. Compare dates, category, amount, status, unpaid balance and suspension dates against the administrator's incident list. | Only the student's own records appear. /driver/violations/E200 returns 403. | ☐ / ☐ |
| 14.2 | As O1 record a violation for V123. Go to Plate lookup and enter V123. E200 → Visitor passes → Visitor fines. | The officer and host see the plate-specific incident. The host's personal balance stays separate. | ☐ / ☐ |
| 14.3 | Copy the visitor fines URL. Open it in the S100 window. | Access denied. A second employee's host boundary is checked by the automated role matrix. | ☐ / ☐ |

## M15 · FR15 · Record an external receipt

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 15.1 | With three active incidents, A1 → Violations → Record payment for an unpaid EGP 300 incident. Enter R1, 300 and today. Click Record payment → Confirm. | The receipt is retained, Paid appears and the unpaid total falls by EGP 300. Suspension remains. | ☐ / ☐ |
| 15.2 | On another unpaid incident try R1 with 300, R2 with 200, then R2 with tomorrow's date. | Duplicate reference, wrong amount and future payment are rejected separately. | ☐ / ☐ |
| 15.3 | Inspect the paid and cancelled records. Copy a payment URL into S100's window. | No second payment or cancelled payment is offered. The student receives 403. The automated tests also submit these forbidden actions directly. | ☐ / ☐ |

## Additional checks

| Step | What to do | Expected result | P / F |
|---|---|---|---|
| 16.1 | Note a permit, receipt and evidence download. Stop with Ctrl+C and restart with python run.py. Sign in again if necessary. | All confirmed records and the evidence file are still accessible. | ☐ / ☐ |
| 16.2 | Leave Availability visible without clicking for 16 minutes. Then open My vehicles. | Sign-in is required even though the count was refreshing. | ☐ / ☐ |
| 16.3 | Open developer tools, choose responsive mode and set width to 360. Visit all four dashboards, enter a registration and inspect audit rows. | Controls remain reachable. Only wide tables scroll horizontally inside their card. | ☐ / ☐ |
| 16.4 | Use Tab, Shift+Tab, Enter and Space. Try to revoke, then choose Go back. Disable JavaScript and repeat. | Focus is visible, actions remain keyboard accessible and a server confirmation page appears when scripts are disabled. | ☐ / ☐ |
| 16.5 | A1 → Audit log. Filter by actor O1 and entity space. Set both dates to today and click Filter. | Recent space changes show the named actor and time. | ☐ / ☐ |

## Browser coverage

An automated headless Chromium 156.0.8078.79 rehearsal checked 28 signed-in page visits at both 360 and 1360 pixels plus sign-in. No document-level horizontal overflow, external asset requests or console errors were observed in that sweep. The [phone screenshot](screenshots/driver-mobile.png) shows the stacked cards. Repeat 16.3 and 16.4 on the two most recent releases of each browser before claiming full NFR7 coverage.

| Browser | Current release and result | Previous release and result |
|---|---|---|
| Chrome | ____ | ____ |
| Edge | ____ | ____ |
| Firefox | ____ | ____ |
| Safari | ____ | ____ |

## Usability exercise for ten classmates

Give every first-time driver the same 20-minute guided tour. Show sign-in, evidence types, navigation and where the permit status appears. Use a clean demo per person. Supply a fictional plate and an example PNG. Then start a five-minute timer. Ask each participant to submit a complete registration and locate the permit status without help. Record any hint as assisted. A pass requires both tasks within five minutes unassisted. The target is at least nine passes. Use participant numbers only.

| Person | Time | Submitted | Found status | Help given | Pass / fail |
|---|---|---|---|---|---|
| 1 | ____ | ☐ | ☐ | ☐ | ____ |
| 2 | ____ | ☐ | ☐ | ☐ | ____ |
| 3 | ____ | ☐ | ☐ | ☐ | ____ |
| 4 | ____ | ☐ | ☐ | ☐ | ____ |
| 5 | ____ | ☐ | ☐ | ☐ | ____ |
| 6 | ____ | ☐ | ☐ | ☐ | ____ |
| 7 | ____ | ☐ | ☐ | ☐ | ____ |
| 8 | ____ | ☐ | ☐ | ☐ | ____ |
| 9 | ____ | ☐ | ☐ | ☐ | ____ |
| 10 | ____ | ☐ | ☐ | ☐ | ____ |

## Ten-minute presentation

| Minutes | Demonstration |
|---|---|
| 0–2 | S1. Start from a clean seed. S100 submits ABC1234 with the sample PNG. A1 opens the evidence, approves and displays the permit. |
| 2–4 | S2. E200 requests V123 for tomorrow at 10:00. A1 approves. Share the eight-hour pass card. |
| 4–6 | S3. O1 shows DENY at 09:59 and ALLOW at 10:00. Check the student's current plate, confirm entry and change one free tile. Watch the student's counter refresh. |
| 6–8 | S4. Record three incidents for ABC1234 with two categories. Show the EGP 300 maximum, the owner block, a refused entry and a saved exit. Record the fourth and show unchanged dates. |
| 8–10 | Record a full external receipt. Try duplicate and wrong amounts on another fine. Cancel two unpaid mistakes to release the block. Show an unregistered plate lookup and the audit trail. Finish with the test report. |

## Team results

| Run date | Tester | Case and browser | Actual result | P / F | Evidence or defect |
|---|---|---|---|---|---|
| ____ | ____ | ____ | ____ | ____ | ____ |
| ____ | ____ | ____ | ____ | ____ | ____ |
| ____ | ____ | ____ | ____ | ____ | ____ |
| ____ | ____ | ____ | ____ | ____ | ____ |
| ____ | ____ | ____ | ____ | ____ | ____ |

Keep this table for genuine team results. The [automated report](TEST_REPORT.md) records the development checks separately.

