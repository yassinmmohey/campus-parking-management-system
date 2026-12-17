# Phase 3 test report

**Run date** 2026-12-17, on the local Linux verification computer. Python 3.12.14, Flask 3.1.3, Werkzeug 3.1.9 and pytest 9.2.0. The application clock reads Cairo time. Acceptance tests use 2026-12-18 at 10:00 as their starting instant.

## Result

All 15 acceptance scenarios passed. AT06 and AT07 have isolated alternatives, yielding 17 acceptance invocations. The full suite also includes domain, HTTP, role, concurrency, persistence and policy tests. Tests start with fresh temporary SQLite files. No live records or external gate hardware were used.

```text
$ python -m pytest -q
......................................................                   [100%]
54 passed in 9.01s
```

| Acceptance | Requirement | Function in tests/test_acceptance_AT01_AT15.py | Result |
|---|---|---|---|
| AT01 | FR1 | `test_AT01_access` | Pass |
| AT02 | FR2 | `test_AT02_accounts` | Pass |
| AT03 | FR3 | `test_AT03_setup` | Pass |
| AT04 | FR4 | `test_AT04_registration` | Pass |
| AT05 | FR5 | `test_AT05_review` | Pass |
| AT06 | FR6 | `test_AT06_permit` | Pass |
| AT07 | FR7 | `test_AT07_move` | Pass |
| AT08 | FR8 | `test_AT08_availability` | Pass |
| AT09 | FR9 | `test_AT09_visitor` | Pass |
| AT10 | FR10 | `test_AT10_gate` | Pass |
| AT11 | FR11 | `test_AT11_crossings` | Pass |
| AT12 | FR12 | `test_AT12_enforcement` | Pass |
| AT13 | FR13 | `test_AT13_cancel` | Pass |
| AT14 | FR14 | `test_AT14_privacy` | Pass |
| AT15 | FR15 | `test_AT15_payment` | Pass |

The HTTP role matrix complements AT01, AT06, AT14 and AT15. It checks browser redirects, 403 responses, POST restrictions and access to evidence. The gate failure test deliberately raises an internal error to verify DENY. The move test injects an insert failure after revocation and verifies rollback. SQLite tests reopen the database, retry 100 messages twice, reject ledger edits and sample 20 mixed changes. A concurrent plate test runs two writers on different connections.

## Performance · NFR1

The local threaded Flask development server ran in a disposable directory seeded with `python scripts/seed_demo.py --load`. The database held 5,000 accounts, two general zones and 200 spaces. The standard-library client ran `python scripts/load_test.py --distinct` against loopback. It signed in 100 distinct users before measurement, staggered requests to /spaces at one request per user every ten seconds, and submitted ten gate checks per second concurrently. Each check queried a known gate with an unknown credential, verified the expected refusal and wrote a decision. Timings include local HTTP round trips. The 95th percentile uses the nearest rank. A failed request counts as a miss.

```text
100 distinct accounts · 2 x 10 seconds
Pages · 200 requests · 100.0% under 2 s · p95 0.062 s · 0 errors
Gate checks · 200 requests · 100.0% under 2 s · p95 0.069 s · 0 errors
```

Both short runs meet the 95% target for this environment. The benchmark excludes initial sign-in and external network latency. It is not a sustained capacity guarantee.

## Browser and installation evidence

- Fresh Git clone into a different directory, new venv, package installation, demo seed and `python run.py` succeeded. GET /health returned `{"status":"ok"}`. GET /login returned the expected title. A keyed curl check for an unknown ID returned DENY with a normalized plate.
- Headless Chromium 156.0.8078.79 loaded the sign-in page and 28 authenticated page visits at 1360 and 360 pixels. The sweep recorded zero browser errors, off-origin requests or document overflow. Screenshots are in [screenshots](screenshots).
- Four separate browser sessions in the rehearsal represented the student, administrator, employee and officer using isolated browser contexts. They exercised a registration upload and approval, a gate ALLOW and matching entry, a saved tile change, a visitor pass approval, three two-category fines, payment and early release after cancellation. The counter changed in 1.85 seconds. The final displayed outstanding amount was EGP 300. No browser errors occurred in the completed run.
- `python -m compileall app`, Ruff lint and formatting checks succeeded. The checkout ignored the virtual environment, .env, database and uploads. A scan found no unfinished implementation markers.
- The 99% monthly target, two-year operational retention, ten-participant usability exercise, physical gate behavior, actual Windows/macOS installation and the full browser matrix remain outside these local results. The [manual guide](MANUAL_TEST_GUIDE.md) has blank results tables for the team.

## Captured verbose output

```text
$ python -m pytest -v
============================= test session starts ==============================
platform linux -- Python 3.12.14, pytest-9.2.0, pluggy-1.7.0 -- /workspace/work/verify/venv/bin/python
cachedir: .pytest_cache
rootdir: /workspace/work/verify
configfile: pytest.ini
testpaths: tests
collecting ... collected 54 items

tests/test_acceptance_AT01_AT15.py::test_AT01_access PASSED              [  1%]
tests/test_acceptance_AT01_AT15.py::test_AT02_accounts[onboard] PASSED   [  3%]
tests/test_acceptance_AT01_AT15.py::test_AT03_setup[empty] PASSED        [  5%]
tests/test_acceptance_AT01_AT15.py::test_AT04_registration PASSED        [  7%]
tests/test_acceptance_AT01_AT15.py::test_AT05_review PASSED              [  9%]
tests/test_acceptance_AT01_AT15.py::test_AT06_permit[True] PASSED        [ 11%]
tests/test_acceptance_AT01_AT15.py::test_AT06_permit[False] PASSED       [ 12%]
tests/test_acceptance_AT01_AT15.py::test_AT07_move[True] PASSED          [ 14%]
tests/test_acceptance_AT01_AT15.py::test_AT07_move[False] PASSED         [ 16%]
tests/test_acceptance_AT01_AT15.py::test_AT08_availability PASSED        [ 18%]
tests/test_acceptance_AT01_AT15.py::test_AT09_visitor PASSED             [ 20%]
tests/test_acceptance_AT01_AT15.py::test_AT10_gate PASSED                [ 22%]
tests/test_acceptance_AT01_AT15.py::test_AT11_crossings PASSED           [ 24%]
tests/test_acceptance_AT01_AT15.py::test_AT12_enforcement PASSED         [ 25%]
tests/test_acceptance_AT01_AT15.py::test_AT13_cancel PASSED              [ 27%]
tests/test_acceptance_AT01_AT15.py::test_AT14_privacy PASSED             [ 29%]
tests/test_acceptance_AT01_AT15.py::test_AT15_payment PASSED             [ 31%]
tests/test_controllers_security.py::test_role_matrix[S100] PASSED        [ 33%]
tests/test_controllers_security.py::test_role_matrix[E200] PASSED        [ 35%]
tests/test_controllers_security.py::test_role_matrix[A1] PASSED          [ 37%]
tests/test_controllers_security.py::test_role_matrix[O1] PASSED          [ 38%]
tests/test_controllers_security.py::test_login_lock_and_change PASSED    [ 40%]
tests/test_controllers_security.py::test_csrf_timeout_headers PASSED     [ 42%]
tests/test_controllers_security.py::test_gate_http PASSED                [ 44%]
tests/test_controllers_security.py::test_presentation_flow PASSED        [ 46%]
tests/test_nfr.py::test_restart PASSED                                   [ 48%]
tests/test_nfr.py::test_replay_100 PASSED                                [ 50%]
tests/test_nfr.py::test_sample_20_changes PASSED                         [ 51%]
tests/test_nfr.py::test_duplicate_race PASSED                            [ 53%]
tests/unit/test_models.py::test_credential_substitution PASSED           [ 55%]
tests/unit/test_models.py::test_plate[abc-1234] PASSED                   [ 57%]
tests/unit/test_models.py::test_plate[ABC 1234] PASSED                   [ 59%]
tests/unit/test_models.py::test_plate[ABC1234] PASSED                    [ 61%]
tests/unit/test_models.py::test_password[abcdefgh] PASSED                [ 62%]
tests/unit/test_models.py::test_password[abc123] PASSED                  [ 64%]
tests/unit/test_models.py::test_password[12345678] PASSED                [ 66%]
tests/unit/test_models.py::test_categories[1] PASSED                     [ 68%]
tests/unit/test_models.py::test_categories[2] PASSED                     [ 70%]
tests/unit/test_models.py::test_categories[3] PASSED                     [ 72%]
tests/unit/test_models.py::test_categories[4] PASSED                     [ 74%]
tests/unit/test_models.py::test_categories[5] PASSED                     [ 75%]
tests/unit/test_models.py::test_categories[6] PASSED                     [ 77%]
tests/unit/test_models.py::test_categories[7] PASSED                     [ 79%]
tests/unit/test_policies.py::test_individual_rules PASSED                [ 81%]
tests/unit/test_policies.py::test_move_rollback PASSED                   [ 83%]
tests/unit/test_policies.py::test_database_constraints PASSED            [ 85%]
tests/unit/test_policies.py::test_semester_missing PASSED                [ 87%]
tests/unit/test_policies.py::test_suspension_boundaries PASSED           [ 88%]
tests/unit/test_policies.py::test_crossing_order PASSED                  [ 90%]
tests/unit/test_policies.py::test_file_validation PASSED                 [ 92%]
tests/unit/test_policies.py::test_domain_zone_and_tariff PASSED          [ 94%]
tests/unit/test_policies.py::test_incident_fields[-choices0] PASSED      [ 96%]
tests/unit/test_policies.py::test_incident_fields[ZA-choices1] PASSED    [ 98%]
tests/unit/test_policies.py::test_incident_fields[ZA-choices2] PASSED    [100%]

============================== 54 passed in 6.45s ==============================
```

