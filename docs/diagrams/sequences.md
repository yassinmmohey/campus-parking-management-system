# Runtime sequences

The arrows abbreviate blueprint validation and response rendering. Each user or controller request is a separate transaction. The server commits before it sends a successful response.

## 1. Sign in

```mermaid
sequenceDiagram
    Browser->>AuthController: Submit ID, password and CSRF token
    AuthController->>AuthService: login
    AuthService->>Account: attempt(password, now)
    Account-->>AuthService: success, failure or lock
    AuthService->>Stores: Save counters even on refusal
    opt Success
    AuthService->>Stores: Open expiring ticket
    end
    AuthController-->>Browser: Login error, password change or overview
```

## 2. Apply and issue

```mermaid
sequenceDiagram
    Driver->>RegistrationService: Submit vehicle and evidence
    RegistrationService->>Registration: validate
    RegistrationService->>Stores: Pending row and audit
    Administrator->>RegistrationService: Review evidence and eligibility
    alt Approve
    RegistrationService->>Registration: approve
    opt No active permit
    RegistrationService->>PermitService: issue until semester end
    PermitService->>Stores: Insert permit and audit
    end
    else Reject
    RegistrationService->>Registration: reject with reason
    end
    RegistrationService->>Stores: Save review and actor
    Driver->>Stores: Read own status through driver controller
```

## 3. Host a visitor

```mermaid
sequenceDiagram
    Host->>VisitorPassService: Request visit
    VisitorPassService->>Stores: Check open limit and store pending
    Administrator->>VisitorPassService: Decide
    alt Approved
    VisitorPassService->>VisitorPass: approve with ID and eight-hour expiry
    else Refused
    VisitorPassService->>VisitorPass: reject with reason
    end
    VisitorPassService->>Stores: Save and audit
    Host->>Guest: Share approved details
```

## 4. Gate check and independent crossing

```mermaid
sequenceDiagram
    Controller->>GateService: Keyed check at event time
    GateService->>Stores: Resolve gate, credential, suspension and counts
    GateService->>Gate: check_entry with evaluation callback
    Gate->>GateRuleChain: Evaluate in priority order
    GateRuleChain-->>Gate: First reason or success
    GateService->>Stores: Log decision
    GateService-->>Controller: ALLOW or DENY after commit
    opt Confirmed physical movement
    Controller->>GateService: crossing with message ID
    alt Existing ID
    GateService-->>Controller: Acknowledge duplicate
    else New message
    GateService->>Stores: Match unused ALLOW or latest crossing
    GateService->>Gate: record_crossing
    GateService->>Stores: Insert once with any review flag
    end
    end
```

## 5. Record and suspend

```mermaid
sequenceDiagram
    Officer->>ViolationService: Record incident
    ViolationService->>FineCalculator: Maximum of selected categories
    ViolationService->>Stores: Resolve subject and incident semester
    ViolationService->>Stores: Save unpaid violation and audit
    ViolationService->>SuspensionPolicy: recount
    opt Third active and no prior block
    SuspensionPolicy->>Stores: Insert seven-day block and audit
    end
    ViolationService-->>Officer: ID, charge and status
```

## 6. Cancel and recount

```mermaid
sequenceDiagram
    Administrator->>ViolationService: Cancel with reason
    ViolationService->>Violation: cancel if unpaid
    ViolationService->>Stores: Persist cancellation and reason
    ViolationService->>SuspensionPolicy: recount paid and unpaid
    opt Fewer than three and block is running
    SuspensionPolicy->>Suspension: end_now
    SuspensionPolicy->>Stores: Save release and audit
    end
    ViolationService-->>Administrator: Confirm after commit
```
