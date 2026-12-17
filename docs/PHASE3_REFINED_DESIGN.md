# Phase 3 refined design

Cairo University · Faculty of Computers and Artificial Intelligence · Fall 2026

| Team member | University ID |
|---|---|
| Youssef Ahmed Anwar | 20255051 |
| Yassin Mohamed MoheyEldin | 20255009 |
| Ammar Hatem Saeed | 20255056 |
| Malek Hesham Salah | 20255011 |
| Mahmoud Mohamed Mahmoud | 20255063 |
| Yassien Mohamed Farag | 20255022 |

## Architecture and dependency direction

```mermaid
flowchart TD
  U[Browser] --> C[Flask blueprints]
  G[External gate controller] --> C
  C --> S[Injected application services]
  C --> V[Jinja views]
  V --> U
  S --> M[Pure domain entities]
  S --> R[Repository protocols]
  S --> K[Clock and rule interfaces]
  Q[SQLite implementations] -. implement .-> R
  Q --> DB[(SQLite WAL)]
  F[Application factory] --> S
  F --> Q
```

In [create_app](../app/__init__.py), each non-static request opens one SQLite connection. The factory composes the repository implementations, [services](../app/services/container.py), rule policy and clock. The security guard verifies the browser session or gate key. The controller reads inputs, calls the use case and selects a representation. Read-only lists go through typed store ports. The view displays fields, messages and navigation. Only the model layer changes business state.

The database uses foreign keys and WAL. A write-intent transaction begins before eligibility, limits and duplicate checks. A successful response commits before transmission. HTTP failures and unhandled exceptions roll back. Wrong-password attempts return the login form with a normal response so the failure counter commits. A database outage cannot yield an ALLOW. File bytes are outside SQLite and use random names. An interrupted save can leave an unreferenced private file. An operational backup must preserve both the database and upload folder.

See [MVC](diagrams/mvc.md), [class diagram](diagrams/classes.md), [six sequences](diagrams/sequences.md), [SOLID analysis](SOLID_ANALYSIS.md) and [decision record](IMPLEMENTATION_DECISIONS.md).

## Phase 2 mapping and deviations

Camel-case identifiers translate to snake_case, including universityId → university_id and isValidAt → is_valid_at. Leading underscores hold private data and read-only properties expose it. Constructors accept typed values for reconstruction. Fields added to preserve relationships replace object cycles with IDs.

| Analysis type | Implementation and operations | Refinement and reason |
|---|---|---|
| AccessCredential | access_credential.py · is_valid_at, in_window | Abstract status enables ordered denial rules. A pending visitor request has null ID and expiry. |
| Permit | permit.py · revoke, expire, is_valid_at | Database permit_id maps to credential_id. Owner and registration references support one live permit. |
| VisitorPass | visitor_pass.py · approve, reject, is_valid_at | A request_id precedes pass_id. The view derives expired from the approved window. Host ID scopes lookups. |
| Account | account.py · authenticate, change_password, deactivate, attempt | attempt isolates lock timing. Deactivation reason goes into audit. A separate session table supports forced logout. |
| Registration | registration.py · validate, approve, reject | Retains owner, submitted name and contact, original upload name and opaque storage key. Audit links reviewer and reason. |
| PermitMoveRequest | permit_move_request.py · approve, reject | Source permit, target registration and owner prevent stale replacements. |
| Semester | semester.py · contains, is_eligible, replace_list | The roster uses keyed rows. Parse into two temporary maps. Runtime single-ID reads use the repository to avoid loading 5,000 names. |
| ParkingZone | parking_zone.py · free_count, last_update | A tuple models snapshots. The live projection computes equivalent grouped SQL totals in one query. |
| ParkingSpace | parking_space.py · update | zone_id records membership. |
| Gate | gate.py · check_entry, record_crossing | Pass the evaluator as a keyword callback and optionally bind a consumed decision. Permit unknown gate refusals in the log. |
| GateDecision | gate_decision.py · is_allowed | Adds decision_id for consumption and tie breaking. |
| Crossing | crossing.py · mark_for_review | Adds gate_id and optional unique decision_id. Anomalies persist. |
| Violation | violation.py · calculate_fine, cancel, mark_paid | A tuple prevents category mutation. The service and entity share the calculator. Subject key and semester preserve historical attribution. |
| Suspension | suspension.py · is_active_at, end_now | Original end and optional ended_at preserve history. Subject and semester form the unique key. |
| Payment | payment.py · is_valid_for | The violation ID is unique. The model uses Decimal and SQLite stores whole EGP. |
| AuditEntry | audit_entry.py | New append-only ledger with a generated sequence ID for NFR6. |

The enum file preserves the specified role, permit, registration, request, space, direction, category and violation vocabularies. DenyReason adds contract strings. Service, repository, time, error, file and identity helpers are implementation refinements. The Phase 2 negotiation and justified owner decision are preserved. A permit gives access only when a general space is free. It creates no reservation.

## Object-oriented evidence

| Principle | Inspect | Observable behavior |
|---|---|---|
| Encapsulation | Permit.revoke, VisitorPass.approve, Violation.cancel | Properties have no setters. Terminal states reject further actions. |
| Inheritance | AccessCredential → Permit and VisitorPass, SQLiteRepository → SQLitePermit, ParkingError → ValidationError | Inherited plate normalization, common SQL mapping and consistent error handling |
| Polymorphism | ValidWindow.evaluate calls credential.is_valid_at, FineCalculator calls charge, services call Clock.now | Status and pricing decisions depend on the concrete object. |
| Abstraction | AccessCredential, GateRule, FineRule, Clock and repository protocols | Controllers use stable entry points without knowing storage details. |

## Patterns in operation

| Pattern | Implementation |
|---|---|
| Repository | Reader, RecordStore and Repository describe persistence. SQLiteRepository maps database aliases to typed objects. |
| Strategy | FineCategory quotes an amount for matching categories. GateRule implementations each evaluate one condition. |
| Chain of responsibility | GateRuleChain stops at the first refusal. Its constructor accepts an alternative ordered tuple. |
| Factory method | PermitService.issue constructs an active permit from an approved record and owner role. The caller sets the permitted end time. |
| Dependency injection | build_services passes the same store ports, clock and audit service to each collaborator. Tests supply FixedClock. |
| Application factory | create_app accepts configuration, storage directory and clock. Tests can build independent apps without global connections. |
| Unit of work | Request hooks and the script transaction context group each operation. A move failure restores the original permit and log. |

## Availability and operations

The owner requires at least 99% monthly availability for 06:00–22:00 Cairo time, including planned downtime. A deployment operator should sample GET /health each minute during this interval, alert on non-200 or a missing response and record healthy minutes divided by all scheduled minutes. For a 30-day month, 28,800 minutes allow 288 unavailable minutes. A local run demonstrates recovery and health signaling only. It cannot establish a monthly service level.

Schedule maintenance outside that window. Use a supervised production server with TLS and private keys, restrict data-directory access, test restores and use SQLite's online backup API plus a matching upload snapshot. Store protected backups through at least two years after each semester. Keep deployment secrets out of backups shared for grading. During downtime the external controller refuses automatic admission, officers follow manual procedures and vehicles can exit independently. All records serve parking purposes only.

