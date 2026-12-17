# Layer dependencies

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
