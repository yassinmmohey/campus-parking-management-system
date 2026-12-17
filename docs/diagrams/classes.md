# Refined class diagram

AccessCredential and all types marked Phase2 come from the analysis model. AuditEntry, repositories, services, policies and clocks are Phase 3 additions. Properties expose the private fields. The diagrams condense collection types and omit getters. Association counts describe stored records. Operational limits apply only to live records.

```mermaid
classDiagram
  class AccessCredential {
    <<abstract>>
    -str credential_id
    -str plate
    -datetime start
    -datetime expiry
    +in_window(time) bool
    +is_valid_at(time) bool
  }
  class Permit {
    <<Phase2>>
    -PermitType type
    -str owner
    -str registration_id
    -PermitStatus status
    -str revocation_reason
    +revoke(reason) None
    +expire(time) None
    +is_valid_at(time) bool
  }
  class VisitorPass {
    <<Phase2>>
    -str guest_name
    -str guest_contact
    -str purpose
    -str host
    -str request_id
    -RequestStatus status
    -str rejection_reason
    +approve() None
    +reject(reason) None
    +is_valid_at(time) bool
  }
  class Account {
    <<Phase2>>
    -str university_id
    -str name
    -str contact
    -Role role
    -str password_hash
    -bool active
    -int failed_attempts
    -datetime locked_until
    -bool temporary_password
    +authenticate(password) bool
    +attempt(password, time) bool
    +change_password(password) bool
    +deactivate(reason) None
  }
  class Registration {
    <<Phase2>>
    -str registration_id
    -str plate
    -str make
    -str colour
    -str evidence
    -str original_name
    -str owner
    -str name
    -str contact
    -RegistrationStatus status
    -str rejection_reason
    +validate() bool
    +approve() None
    +reject(reason) None
  }
  class PermitMoveRequest {
    <<Phase2>>
    -str request_id
    -str target_plate
    -str permit_id
    -str registration_id
    -str owner
    -RequestStatus status
    +approve() None
    +reject() None
  }
  class Semester {
    <<Phase2>>
    -date start
    -date end
    -dict eligibility_names
    -dict eligibility_roles
    +contains(date) bool
    +is_eligible(id) bool
    +replace_list(csv) bool
  }
  class ParkingSpace {
    <<Phase2>>
    -str space_id
    -SpaceStatus status
    -str updated_by
    -datetime updated_at
    -str zone_id
    +update(status, by, time) None
  }
  class ParkingZone {
    <<Phase2>>
    -str zone_id
    -str name
    -bool general
    -tuple spaces
    +free_count() int
    +last_update() datetime
  }
  class GateDecision {
    <<Phase2>>
    -str gate_id
    -str plate
    -str credential_id
    -datetime time
    -bool allowed
    -str reason
    -int decision_id
    +is_allowed() bool
  }
  class Crossing {
    <<Phase2>>
    -str message_id
    -str plate
    -datetime time
    -Direction direction
    -str gate_id
    -bool needs_review
    -int decision_id
    +mark_for_review() None
  }
  class Gate {
    <<Phase2>>
    -str gate_id
    -str location
    +check_entry(plate, id, time) GateDecision
    +record_crossing(message_id, plate, direction, time, decision_id) Crossing
  }
  class Violation {
    <<Phase2>>
    -str violation_id
    -str plate
    -datetime incident_time
    -str location
    -tuple categories
    -Decimal amount
    -str subject_key
    -date semester
    -ViolationStatus status
    -str cancellation_reason
    +calculate_fine() Decimal
    +cancel(reason) None
    +mark_paid() None
  }
  class Suspension {
    <<Phase2>>
    -str subject_key
    -datetime start
    -datetime end
    -date semester
    -datetime ended_at
    +is_active_at(time) bool
    +end_now(time) None
  }
  class Payment {
    <<Phase2>>
    -str receipt_reference
    -Decimal amount
    -date payment_date
    -str violation_id
    +is_valid_for(fine, today) bool
  }
  class AuditEntry {
    <<Phase3>>
    -str actor
    -str action
    -str entity
    -str entity_id
    -datetime timestamp
    -str details
    -int audit_id

  }
  AccessCredential <|-- Permit
  AccessCredential <|-- VisitorPass
  Account "1" --> "*" Registration : owns
  Account "1" --> "*" VisitorPass : hosts
  Account "1" --> "*" Permit : history
  Registration "1" --> "*" Permit
  PermitMoveRequest "*" --> "1" Registration : target
  PermitMoveRequest "*" --> "1" Permit : source
  ParkingZone "1" --> "*" ParkingSpace
  Gate "1" --> "*" Crossing
  Gate "0..1" --> "*" GateDecision
  Semester "1" --> "*" Violation
  Semester "1" --> "*" Suspension
  Violation "1..*" --> "0..1" Suspension : subject and term
  Violation "1" --> "0..1" Payment
  AuditService --> AuditEntry : appends
  AuditEntry ..> Account : actor ID or system
  RegistrationService --> Registration
  RegistrationService --> PermitService
  PermitService --> Permit
  VisitorPassService --> VisitorPass
  GateService --> Gate
  GateService --> GateRuleChain
  GateRuleChain o-- GateRule
  GateRule ..> AccessCredential
  ViolationService --|> SuspensionPolicy
  ViolationService --> FineCalculator
  FineCalculator o-- FineRule
  FineRule <|-- FineCategory
  Service --> Clock
  Clock <|-- SystemClock
  Clock <|-- FixedClock
  Service --> Stores
  Stores o-- Repository
  Repository <.. SQLiteRepository
  SQLiteRepository <|-- SQLitePermit
  SQLiteRepository <|-- SQLiteRegistration
  Service --> AuditService
  Service <|-- AccountService
  Service <|-- AuthService
  Service <|-- SetupService
  Service <|-- SpaceService
  Service <|-- PermitService
  Service <|-- RegistrationService
  Service <|-- GateService
  Service <|-- VisitorPassService
  Service <|-- SuspensionPolicy
  Service <|-- PaymentService
  GateRule <|-- RegisteredGate
  GateRule <|-- PlateMatch
  GateRule <|-- NotRevoked
  GateRule <|-- Approved
  GateRule <|-- ValidWindow
  GateRule <|-- NotSuspended
  GateRule <|-- Capacity
```

The Python enum definitions are in [enums.py](../../app/models/enums.py). GateDecision permits an absent registered gate association for logged unknown-gate refusals. The supplied ID remains in the decision.

