### ✕ 1 test failed · 1 type error · 2 changed lines not covered

| | 3.11 | 3.12 | 3.13 | 3.14 |
|:--|:--:|:--:|:--:|:--:|
| **Linux** | ✓ 215 | ✓ 215 | ✕ 214 / 1 failed | ✓ 215 |
| **Windows** | ✓ 212 | ✓ 212 | ✕ 211 / 1 failed | ✓ 212 |
| **macOS** | ✓ 215 | ✓ 215 | ✕ 214 / 1 failed | ✓ 215 |
| **Lint** | ruff ✓ | ty ✕ 1 error | | |

<sub>Windows: 3 tests skipped by the project (`@pytest.mark.skipif(sys.platform == "win32")`).</sub>

#### Failed: `tests/test_parse.py::test_leaf` &nbsp;·&nbsp; 3.13 on all OSes

```text
    def test_leaf():
>       assert parse(" a ").kind is Kind.LEAF
E       AssertionError: assert None is <Kind.LEAF: 1>
E        +  where None = Node(text='a', kind=None).kind

tests/test_parse.py:14: AssertionError
```

#### Type error: [`src/mylib/parse.py:12`](https://github.com/mde-pach/kixit-trash-ci/blob/main/README.md)

```text
error[invalid-argument-type]: Argument `kind` expects `Kind`, found `None`
```

#### Coverage of the changed lines: 82% (9 of 11) — needs 100%

| File | Changed lines | Not covered |
|:--|--:|:--|
| [`src/mylib/parse.py`](https://github.com/mde-pach/kixit-trash-ci/blob/main/README.md) | 8 | [41–42](https://github.com/mde-pach/kixit-trash-ci/blob/main/README.md) |
| [`src/mylib/nodes.py`](https://github.com/mde-pach/kixit-trash-ci/blob/main/README.md) | 3 | — |

Total coverage: 96.4% (project minimum 95%).

<details><summary>Full test log for 3.13 · Linux</summary>

```text
============================= test session starts ==============================
platform linux -- Python 3.13.9, pytest-9.1.0
collected 218 items

tests/test_nodes.py ........................................ [ 18%]
tests/test_parse.py ......F................................. [ 37%]
...
=================== 1 failed, 214 passed, 3 skipped in 4.21s ===================
```
</details>

---
<sub>kixit 1.2.0 · [run 50093001234](https://github.com/mde-pach/kixit-trash-ci/actions) · commit `6a66588`</sub>
