# Traceability

Use [the acceptance suite](../tests/test_acceptance_AT01_AT15.py) for business behavior and [the HTTP suite](../tests/test_controllers_security.py) for user and role boundaries. The manual codes refer to [this guide](MANUAL_TEST_GUIDE.md). Paths for templates are relative to `app/views/templates` and end in `.html`. The route prefix identifies the blueprint, except that spaces are served by spaces_controller and the simulator by officer_controller.

| User needs | Requirement | Use cases | Service in app/services | Routes | Views | Automated function | Manual |
|---|---|---|---|---|---|---|---|
| UR10 | FR1 · Sign in, lockout and password change | UC01, UC02 | AuthService | `/login · /change-password` | auth/login · auth/password | `test_AT01_access` | M1 |
| UR11 | FR2 · Eligible accounts and deactivation | UC03 | AccountService | `/admin/accounts` | admin/accounts | `test_AT02_accounts` | M2 |
| UR11 | FR3 · Semester, roster, gates, zones and spaces | UC04 | SetupService | `/admin/setup` | admin/setup | `test_AT03_setup` | M3 |
| UR1, UR2 | FR4 · Submit vehicle evidence | UC06, UC07 | RegistrationService.submit | `/driver/registrations/new` | driver/register | `test_AT04_registration` | M4 |
| UR1, UR2, UR6 | FR5 · Review and issue a digital permit | UC08 | RegistrationService.review | `/admin/registrations` | admin/queue · admin/detail | `test_AT05_review` | M5 |
| UR1, UR2, UR6 | FR6 · View, expire and revoke permits | UC10, UC11 | PermitService | `/driver/permit · /admin/permits` | driver/permit · admin/permits | `test_AT06_permit` | M6 |
| UR12, UR6 | FR7 · Transfer an active permit | UC12, UC13 | PermitService.move / review | `/driver/permit/move · /admin/permit-moves` | driver/permit · admin/queue | `test_AT07_move` | M7 |
| UR3, UR8 | FR8 · Officer observations and live zone totals | UC14, UC15 | SpaceService | `/spaces · /officer/spaces` | spaces/availability · spaces/grid | `test_AT08_availability` | M8 |
| UR4, UR5, UR6 | FR9 · Request, review and share visitor passes | UC16, UC17, UC18 | VisitorPassService | `/host/passes · /admin/passes` | host/new · host/passes · admin/queue | `test_AT09_visitor` | M9 |
| UR1, UR2, UR5, UR7 | FR10 · Gate decision and refusal log | UC19, UC20 | GateService.check / GateRuleChain | `/api/gate/check · /gate-simulator · /officer/gate-log` | officer/gate · officer/log | `test_AT10_gate` | M10 |
| UR7 | FR11 · Confirm crossings and flag anomalies | UC21 | GateService.crossing | `/api/gate/crossing · /officer/crossings` | officer/crossings · officer/crossing | `test_AT11_crossings` | M11 |
| UR8, UR9 | FR12 · Calculate fines and apply suspensions | UC22 | ViolationService.record / SuspensionPolicy | `/officer/violations/new` | officer/record | `test_AT12_enforcement` | M12 |
| UR13 | FR13 · Cancel mistakes and recount | UC25 | ViolationService.cancel | `/admin/violations` | admin/violations | `test_AT13_cancel` | M13 |
| UR9 | FR14 · View personal and visitor balances | UC24 | ViolationService.report | `/driver/violations · /host/passes/<id>/violations · /officer/plates` | report | `test_AT14_privacy` | M14 |
| UR6, UR9 | FR15 · Record an external receipt | UC27 | PaymentService | `/admin/violations/<id>/payment` | admin/payment | `test_AT15_payment` | M15 |

## Non-functional evidence

| ID | Acceptance target | Evidence |
|---|---|---|
| NFR1 | 95% under 2 seconds for each workload | scripts/load_test.py and [measured results](TEST_REPORT.md) |
| NFR2 | Authenticated, authorized, hashed and idle-limited | security.py, sqlite_sessions.py, test_controllers_security.py |
| NFR3 | 99% of 06:00–22:00 minutes | /health and [availability design](PHASE3_REFINED_DESIGN.md) · long-term measurement outstanding |
| NFR4 | 9 of 10 learners complete in five minutes | [Classroom protocol](MANUAL_TEST_GUIDE.md) · participant study outstanding |
| NFR5 | Confirmed saves survive restart, zero replay duplicates | tests/test_nfr.py · test_restart and test_replay_100 |
| NFR6 | Actor and time for 20 sampled changes, retain ≥2 years | AuditService, schema.sql triggers, test_sample_20_changes · retention is an operational obligation |
| NFR7 | 360 px and two current releases of four browser families | [Manual compatibility grid](MANUAL_TEST_GUIDE.md) and local Chromium evidence |

