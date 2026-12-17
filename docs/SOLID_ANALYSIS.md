# SOLID in the parking prototype

## S · Single responsibility

[Plate normalization](../app/utils/plate.py) canonicalizes input once across registrations, guest passes, gates and violations. [FineCalculator](../app/services/fine_rules.py) ranks charges. [SuspensionPolicy](../app/services/violation_service.py) counts and adjusts blocks. [AuditService](../app/services/audit_service.py) stamps changes. The controller handles form fields and responses while each SQLite mapper owns its table and projections. A currency change belongs to the tariff, a new database column to the model and mapper, and a layout change to the view.

## O · Open/closed

[GateRuleChain](../app/services/gate_rules.py) iterates rule objects and returns the first reason. A policy owner can insert another GateRule through construction while keeping each existing method unchanged. Changing order changes the public contract and requires a corresponding acceptance update. FineCategory strategies carry amounts. Adding a tariff needs a new category, configuration and label. The maximum calculator stays unchanged.

## L · Liskov substitution

Both [Permit](../app/models/permit.py) and [VisitorPass](../app/models/visitor_pass.py) supply the abstract status and is_valid_at contracts. Both accept exactly the start and reject exactly the expiry, subject to status. A pending pass returns false without requiring an expiry. ValidWindow uses the abstract API. FixedClock substitutes SystemClock in the same services. See [credential tests](../tests/unit/test_models.py) and [policy tests](../tests/unit/test_policies.py). The integration tests use real temporary SQLite stores, with a controlled failing insert to prove rollback.

## I · Interface segregation

[Repository contracts](../app/repositories/base.py) separate reading, adding and updating. Audit and payment ports expose no delete or update. SessionStore models login activity independently. Only the space port needs availability, and only the decision port needs unused admissions. Clock has one method. The Stores dataclass bundles typed ports to reduce construction noise, though a larger deployment could inject a still narrower set per service.

## D · Dependency inversion

[build_services](../app/services/container.py) accepts repository contracts and a clock. [The app factory](../app/__init__.py) chooses SQLite and the real clock for runtime. [Test fixtures](../tests/conftest.py) inject isolated storage and a deterministic clock. Services perform no SQL, open no connections and obtain time through the clock. Only the clock adapter reads system time. GateService receives a chain instead of building policy in a route.

## Extension exercise for the presentation

Read `test_individual_rules` in [test_policies.py](../tests/unit/test_policies.py). It supplies a valid Check, changes one fact for each rule, then verifies the entire chain against the same result. In `test_domain_zone_and_tariff` a replacement tariff quotes EGP 20 inside the test only. No production fee or controller changes.

