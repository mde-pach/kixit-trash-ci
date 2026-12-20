## ❌ CI: 1 of 4 stages failed

> [!CAUTION]
> 3 test failures on 2 cells · 14 ruff findings (10 shown inline)

| Stage | Result | Details |
|---|---|---|
| Lint | ❌ | ruff 14 (E501×9, F401×5) · ty ✅ |
| Tests | ✅ | 412 ✅ 6 💤 |
| Build | ✅ | sdist + wheel |
| Docs | ⏭️ | skipped |

| | Linux | macOS | Windows |
|---|---|---|---|
| 3.13 | ✅ | ❌ | ✅ |
| 3.14 | ✅ | ✅ | ✅ |

<details><summary>First failures (2 of 3)</summary>

| Test | Cells |
|---|---|
| `tests/test_io.py::test_utf8` | 3.13 macOS |

</details>
