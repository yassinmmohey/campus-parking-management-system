# Campus Parking Management System

Cairo University · Faculty of Computers and Artificial Intelligence · Software Engineering · Fall 2026. This Phase 3 course prototype lets drivers register vehicles, employees host visitors, administrators approve digital credentials and officers record access, occupancy and enforcement. All policies and example identities are simulated.

![Student overview with a digital permit](docs/screenshots/permit.png)

[Sign in](docs/screenshots/login.png) · [Phone view](docs/screenshots/driver-mobile.png) · [Administrator](docs/screenshots/admin.png) · [Space grid](docs/screenshots/grid.png) · [Gate decision](docs/screenshots/gate.png)

## Team

| Team member | University ID |
|---|---|
| Youssef Ahmed Anwar | 20255051 |
| Yassin Mohamed MoheyEldin | 20255009 |
| Ammar Hatem Saeed | 20255056 |
| Malek Hesham Salah | 20255011 |
| Mahmoud Mohamed Mahmoud | 20255063 |
| Yassien Mohamed Farag | 20255022 |

## Features

| Requirement | Capability |
|---|---|
| FR1 | Sign in, lockout and password change |
| FR2 | Eligible accounts and deactivation |
| FR3 | Semester, roster, gates, zones and spaces |
| FR4 | Submit vehicle evidence |
| FR5 | Review and issue a digital permit |
| FR6 | View, expire and revoke permits |
| FR7 | Transfer an active permit |
| FR8 | Officer observations and live zone totals |
| FR9 | Request, review and share visitor passes |
| FR10 | Gate decision and refusal log |
| FR11 | Confirm crossings and flag anomalies |
| FR12 | Calculate fines and apply suspensions |
| FR13 | Cancel mistakes and recount |
| FR14 | View personal and visitor balances |
| FR15 | Record an external receipt |

## Technology and MVC

Python 3.11 or later, Flask, Werkzeug password hashes, Jinja, local CSS and JavaScript, SQLite with foreign keys and WAL, zoneinfo with tzdata, and pytest. Each request gets a new connection. Services use injected repository contracts and a Cairo clock. The domain has no Flask or SQL dependencies.

```mermaid
flowchart LR
  Browser --> Controller[Flask blueprints]
  Controller --> Services
  Services --> Domain
  Services --> Repositories --> SQLite
  Controller --> View[Jinja templates] --> Browser
```

## How to run in 5 minutes

Install Python 3.11 or newer from [python.org](https://www.python.org/downloads/). On Windows select **Add Python to PATH** if offered. Extract the complete ZIP. Open the folder that contains `run.py`. Keep all subfolders together. The first installation downloads packages. The website itself has no external assets.

**Windows, Command Prompt.** In File Explorer, click the folder address bar, type `cmd` and press Enter. Paste one line at a time.

```bat
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python scripts\seed_demo.py
python run.py
```

If Windows only recognizes the Python launcher, replace the first line with `py -3 -m venv venv`. In PowerShell, the activation command is `.\venv\Scripts\Activate.ps1`. If local policy prevents activation, use Command Prompt.

**macOS or Linux.** Open Terminal. Type `cd ` with a trailing space, drag the project folder into the window and press Return. Then run these lines.

```sh
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_demo.py
python run.py
```

Leave the terminal open. Visit [http://127.0.0.1:5000](http://127.0.0.1:5000). Start with **S100**. Choose **Register vehicle**. Use an example PNG from `docs/screenshots` as synthetic evidence. In a private browser window, sign in as **A1** and open **Registrations**. Approve the request and reload the student dashboard.

Press **Ctrl+C** in the server terminal to stop. On later visits activate the same environment and run `python run.py`. If the port is busy, stop the earlier server. [Health check](http://127.0.0.1:5000/health) should return a status of ok.

## Demo accounts

| Role | University ID | Demo password |
|---|---|---|
| Parking administrator | A1 | `Admin#2026a` |
| Security officer | O1 | `Officer#2026a` |
| Security officer | O2 | `Officer#2026b` |
| Student | S100 | `Student#2026a` |
| Student | S101 | `Student#2026b` |
| Employee and visitor host | E200 | `Employee#2026a` |
| Student with a temporary password | S102 | `Temp#12345` |

S103 is eligible without an account for onboarding practice. G1 and G2 are registered. ZA and ZB have 100 spaces each, with 69 and 46 initially free. All credentials above are public demo values. Use fictional data only.

The demo controller key is `campus-demo-2026`. Set `GATE_API_KEY` in the server environment to override it. See [API examples](docs/GATE_API.md). For a fresh non-demo database, set `PARKING_DATA` to a new empty folder and run `python scripts/create_first_admin.py` instead of seeding. Supply a temporary password at the prompt. The first administrator can then configure dates and upload the roster.

The seed command preserves existing accounts. To **replace demo data**, stop the server, run `python scripts/reset_demo.py` and type `RESET`. The script checks a demo marker and saves a local backup before replacing the database, secret and uploads. Each reset overwrites the previous backup. Keep that backup private.

## Automated tests

Activate the environment in the project folder and run `python -m pytest`. No server or demo seed is needed. A fresh temporary database and movable clock isolate each test. Run `python -m pytest -v tests/test_acceptance_AT01_AT15.py` to present the acceptance suite alone.

## Load test

Start a seeded demo server. In a second activated terminal run `python scripts/load_test.py`. This uses 100 separate sessions for S100. It adds simulated gate log entries. Never run the load test on a live campus installation.

For the **5,000-account** measurement, stop the first server. Set a fresh disposable folder using `set PARKING_DATA=benchmark-data` in Command Prompt or `export PARKING_DATA=benchmark-data` in a Unix shell. In that terminal run `python scripts/seed_demo.py --load` then `python run.py`. In another activated terminal run `python scripts/load_test.py --distinct`. Wait for sign-ins and two ten-second cycles. Both percentages must reach 95%. Close both terminals to clear the environment overrides.

## Project structure

| Path | Purpose |
|---|---|
| `run.py`, `app/__init__.py` | Start the site and compose request dependencies |
| `app/models`, `app/services` | Entities, policies, clock and use cases |
| `app/schema.sql`, `app/repositories`, `app/database.py` | Schema, object mappers and transactions |
| `app/controllers`, `app/views`, `app/utils` | Blueprint routes, templates, offline assets and validation |
| `data/` | Private local database, signing secret and evidence created at runtime |
| `scripts/`, `tests/`, `docs/` | Setup, benchmarks, tests, design and submission evidence |

## Documentation

- [Refined design and Phase 2 mapping](docs/PHASE3_REFINED_DESIGN.md) · [SOLID analysis](docs/SOLID_ANALYSIS.md) · [Diagrams](docs/diagrams/README.md)
- [Traceability](docs/TRACEABILITY.md) · [Implementation decisions](docs/IMPLEMENTATION_DECISIONS.md) · [Gate API](docs/GATE_API.md)
- [Manual testing and 10-minute demo](docs/MANUAL_TEST_GUIDE.md) · [Test report](docs/TEST_REPORT.md)
- [Rubric and verification checklist](docs/RUBRIC_CHECKLIST.md) · [GitHub guide](docs/GITHUB_GUIDE.md)

## Limitations

This browser-based prototype runs on loopback with Flask's development server. The controller is simulated. A real deployment needs TLS, private secrets, hardened hosting, backups, monitoring, privacy review and physical gate fail-safe procedures. Monthly uptime, first-time-user performance and the full multi-browser matrix require separate field checks. The project excludes sensors, cameras, plate recognition, automatic allocation, reservations, identity-system changes, banking, printed permits, notifications, towing and special vehicle workflows. Payment takes place externally.

## License

Course project, all rights reserved. See [LICENSE](LICENSE).

## Credits

The student team supplied the Phase 1 requirements, Phase 2 models and Phase 3 specification. The prototype uses the Python, Pallets, SQLite, IANA time zone and pytest projects. The local illustration and icons are SVG. The team should review the code and follow course rules on disclosure of AI assistance.

