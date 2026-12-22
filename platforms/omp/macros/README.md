# OMP macro library

One file per Expression; the file name is the ExpressionId. Load them in this
order (imports must exist before the macros that use them):

| # | Expression | Role | Called from |
|---|---|---|---|
| 1 | `SBI_Function_TQuantile` | t(0.975, df) table + expansion | `SBI_Core` |
| 2 | `SBI_Function_Band` | SBI → band (2/1/0/−1/−2/9) | `SBI_Core` |
| 2b | `SBI_Function_PastBucketOffset` | position of a bucket among past buckets | line macros |
| 3 | `SBI_Core` | **all logic and all settings** | every macro below |
| 4 | `SBI_Conflict_FI_ToDo_Evidence` | To-do conflict, \|SBI\| > 1 | ConflictDef `SBI_FI_Evidence` |
| 5 | `SBI_Conflict_FI_ToDo_Tendency` | To-do conflict, 0.75 < \|SBI\| ≤ 1 | ConflictDef `SBI_FI_Tendency` |
| 6 | `SBI_Conflict_FI_PV` | planning view cell conflict | ConflictDef `SBI_FI_PV` |
| 7 | `SBI_Conflict_FI_ExtraLine` | To-do / conflict info extra line | ConflictDefProperty `ExtraLineExp` |
| 8 | `SBI_Line_Value` | optional key-figure line, item cell | LineSchemeLineDef `ValueFormula` |
| 9 | `SBI_Line_AggrValue` | optional key-figure line, node cell | LineSchemeLineDef `AggrValueFormula` |

The **only** place with environment-specific values is the SETTINGS block at the
top of `SBI_Core`. The upload route fills it automatically from
[`../upload/build_upload.py`](../upload/README.md); these files keep neutral defaults.

Files are plain UTF-8 text. Paste them into the Expression form, or save them
as `.frm` files where your environment loads FileExpressions.

Status: an earlier version was uploaded and parsed in an OMP test environment;
**the current version is not yet tested in OMP** – see [../06-validation.md](../06-validation.md).
