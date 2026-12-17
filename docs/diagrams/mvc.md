# MVC request lifecycle

```mermaid
flowchart LR
  A[Request] --> B[Guard and blueprint]
  B --> C[Use case]
  C --> D[Domain and store]
  D --> C
  C --> B
  B --> E[Jinja or JSON]
  E --> F{Commit successful?}
  F -->|Yes| G[Response]
  F -->|No| H[Rollback and safe error]
```

