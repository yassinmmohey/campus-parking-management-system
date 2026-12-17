# Rubric and release checklist

| Assessment | Evidence | One-minute check |
|---|---|---|
| MVC and object orientation · 20 | app/models/access_credential.py, permit.py, visitor_pass.py, app/controllers, app/views, [design](PHASE3_REFINED_DESIGN.md) | Compare is_valid_at implementations and the shared ValidWindow rule. Open the class diagram. |
| Core features · 15 | app/services, [traceability](TRACEABILITY.md), tests/test_acceptance_AT01_AT15.py | Run `python -m pytest -q tests/test_acceptance_AT01_AT15.py`. Open the driver and administrator screens in separate profiles. |
| Data · 5 | app/schema.sql, app/database.py, app/repositories, tests/test_nfr.py | Find live_plate, active_owner and crossing keys. Run `python -m pytest -q tests/test_nfr.py`. |
| Manual testing | [Guide and blank results](MANUAL_TEST_GUIDE.md), [screenshots](screenshots) | Follow M8 with an officer and a driver. Record your result. |
| Automated testing · bonus 10 | tests/conftest.py, tests/unit, tests/test_controllers_security.py, [test report](TEST_REPORT.md) | Run `python -m pytest -q`. Read the clock boundary cases in AT10. |
| Code quality · 10 | README.md, app/config.py, app/services/errors.py, typed domain, security guard, ruff.toml | Run `python -m compileall -q app` and inspect the role matrix. Ruff is optional. |
| Source repository | .gitignore, commit history, [publication guide](GITHUB_GUIDE.md) | Run `git log --oneline` and `git status`. The team must publish and submit the remote URL. |

## Release evidence

The [report](TEST_REPORT.md) records the executed local checks. These checks are separate from the classroom sign-off, external GitHub publication and monthly service observation.

- [x] Fresh clone, new virtual environment, install, seed and serve.
- [x] Full pytest suite, AT01 through AT15 present.
- [x] Four roles, page access matrix, positive and negative business paths.
- [x] Seven exact gate reasons, ordering and time boundaries.
- [x] Independent decision, crossing, duplicate and anomaly behavior, including exit.
- [x] Maximum charge, single suspension, cancellation, payment and receipt checks.
- [x] Permit uniqueness, atomic move and deactivation.
- [x] Visitor start, duration, limits and review states.
- [x] Calendar validation and atomic roster replacement.
- [x] Hashes, lockout, first-use change, idle timeout and CSRF.
- [x] All Phase 2 classes and associations mapped, plus AuditEntry.
- [x] MVC and four object-oriented principles documented against the implementation.
- [x] SOLID design, clock isolation and dependency injection inspected.
- [x] Local Chromium at 360 px and 1360 px, local assets and console checked.
- [x] Audit sample and database immutability checks.
- [x] README, decisions, traceability, manual guide, report, rubric, publication guide and diagrams reviewed.
- [x] Local commits and ignore rules checked for databases, uploads and environments.
- [x] Source scanned for unfinished markers, placeholder pages and lint failures.

