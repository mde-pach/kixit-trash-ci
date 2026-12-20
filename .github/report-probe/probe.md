## ❌ Not ready to merge: lint and 3 of 9 test cells failed
<sub>ci #8 · [`c284dab`](https://github.com/mde-pach/kixit/commit/c284dabf8d2fc725b02cbee963462dae893973b6) compared with main [`ef85921`](https://github.com/mde-pach/kixit/commit/ef8592103dc367f6e70a0da939c8e16544fed10e) · [workflow run](https://github.com/mde-pach/kixit/actions/runs/50637327539)</sub>

<kbd>🔴 89 tests (+1)</kbd> <kbd>🟠 coverage 87.2 % (−0.2)</kbd> <kbd>🔴 6 lint (+6)</kbd> <kbd>🟢 2m 03s (−23s)</kbd>

<kbd>🐍 3.12</kbd> [<kbd>🟢 Linux</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483194) [<kbd>🔴 macOS</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483197) [<kbd>🟢 Windows</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483171)<br>
<kbd>🐍 3.13</kbd> [<kbd>🟢 Linux</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483161) [<kbd>🔴 macOS</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483244) [<kbd>🟢 Windows</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483213)<br>
<kbd>🐍 3.14</kbd> [<kbd>🟢 Linux</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483153) [<kbd>🔴 macOS</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483163) [<kbd>🟢 Windows</kbd>](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483230)

> [!CAUTION]
> #### [Lint](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483014) · 6 issues, +6 compared with main
> - **ruff** 5 issues: `E402` ×3, `F401` ×1, `I001` ×1
> - **ruff format** 1 file to reformat
> - **ty** clean
>
> <details><summary>Issues by rule</summary>
>
> | Rule | Count | First at |
> |---|--:|---|
> | [`E402`](https://docs.astral.sh/ruff/rules/module-import-not-at-top-of-file) <sub>ruff</sub> | 3 | [`src/kixit/core/plan.py:4`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/core/plan.py#L4) |
> | [`F401`](https://docs.astral.sh/ruff/rules/unused-import) <sub>ruff</sub> | 1 | [`src/kixit/core/plan.py:1`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/core/plan.py#L1) |
> | [`I001`](https://docs.astral.sh/ruff/rules/unsorted-imports) <sub>ruff</sub> | 1 | [`src/kixit/core/plan.py:1`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/core/plan.py#L1) |
> | [`unformatted`](https://docs.astral.sh/ruff/formatter/) <sub>ruff format</sub> | 1 | [`src/kixit/core/plan.py:2`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/core/plan.py#L2) |
>
> <sub>The first 10 of each tool are also shown inline on the Files tab</sub>
>
> </details>

> [!CAUTION]
> #### Tests · 1 failed on 3 of 9 cells
> - **79** passed · **9** skipped
> - **+1** tests compared with main
>
> <details><summary>1 failing test</summary>
>
> | Test | Expected | Got | Failed on |
> |---|---|---|---|
> | [`test_width_on_this_platform`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/tests/test_report_demo.py#L8)<br><sub>[`tests/test_report_demo.py:8`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/tests/test_report_demo.py#L8)</sub> | `<= 72` | `79` | [3.12 macOS](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483197)<br>[3.13 macOS](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483244)<br>[3.14 macOS](https://github.com/mde-pach/kixit/actions/runs/50637327539/job/156249483163) |
>
> </details>

> [!WARNING]
> #### Coverage · 87.2 %, down
> - **−0.2** compared with main
> - **6 of 10** new lines covered
>
> <details><summary>Uncovered new lines</summary>
>
> | File | Lines |
> |---|---|
> | `src/kixit/adapters/pypi.py` | [`25`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/adapters/pypi.py#L25) |
> | `src/kixit/adapters/pypi.py` | [`27–29`](https://github.com/mde-pach/kixit/blob/c284dabf8d2fc725b02cbee963462dae893973b6/src/kixit/adapters/pypi.py#L27-L29) |
>
> </details>

> [!TIP]
> #### Build
> - **Build** [`kixit-0.1.0-py3-none-any.whl`](https://github.com/mde-pach/kixit/actions/runs/50637327539#artifacts) <sub>30 kB</sub> · [`kixit-0.1.0.tar.gz`](https://github.com/mde-pach/kixit/actions/runs/50637327539#artifacts) <sub>23 kB</sub>
