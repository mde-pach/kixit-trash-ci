## ❌ CI failed · 1 of 4 stages

```mermaid
flowchart LR
  L["Lint<br/>14 ruff issues"]:::fail
  T["Tests<br/>412 ✓ · 6 skipped"]:::ok
  B["Build<br/>sdist + wheel"]:::ok
  D["Docs<br/>skipped"]:::skip
  L --> G{{gate}}:::fail
  T --> G
  B --> G
  D -.-> G
  classDef ok fill:#1f6f3b,stroke:#3fb950,color:#fff
  classDef fail fill:#8e1519,stroke:#f85149,color:#fff
  classDef skip fill:#30363d,stroke:#8b949e,color:#ccc
```

```mermaid
pie showData title Tests (6 cells)
  "passed" : 412
  "skipped" : 6
```
