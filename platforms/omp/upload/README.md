# Upload files – the complete SBI build

Ready-to-upload OMP table files. They replace the manual work in the
Expression form, the LineSchemeLineDef form and the Manage Conflicts dialog.

## 1. Set the client values

Edit the **SETTINGS** block at the top of [`build_upload.py`](build_upload.py)
with the answers of the [checklist](../01-checklist.md), then regenerate:

```
python build_upload.py          # files in this folder
python build_upload.py --full   # same rows, full export layout, in ./full
```

The script injects the values into the `SBI_Core` Expression and into the
Version History line property; the macros in [`../macros`](../macros/README.md)
keep neutral defaults. The files committed here are generated with the
defaults (forecast group `Consensus`, base line `Tot. Validated Forecast`,
lag 1, raw sales history, automatic window).

## 2. Upload in this order

| # | File | Rows | Content |
|---|---|---|---|
| 1 | `[Table]Expression.tsv` | 7 | `SBI_Function_TQuantile`, `SBI_Function_Band`, `SBI_Core` (with your settings), 2 To-do conflicts, PV conflict, extra line |
| 2 | `[Table]LineSchemeLineDef.tsv` | 1 | `SBI/LagForecast` – Version History Line, label `SBI Lag Forecast` |
| 3 | `[Table]LineSchemeLineDefProp.tsv` | 1 | `VersionHistory` = `SHV1\|BaseLineDefId=…\|ForecastGroupId=…\|NofCycles=…` |
| 4 | `[Table]ConflictDefGroup.tsv` | 1 | group `SBI` (id and label) |
| 5 | `[Table]ConflictDef.tsv` | 3 | `SBI_FI_Evidence`, `SBI_FI_Tendency` (UserDefined, ForecastItem), `SBI_FI_PV` (PlanningViewCell, Cell) |
| 6 | `[Table]ConflictDefParam.tsv` | 3 | `ConflictTriggers` = no triggers |
| 7 | `[Table]ConflictDefProperty.tsv` | 65 | To-do list, pyramid, form, planning view, conflict overview report |
| opt. | `optional/[Table]Expression.tsv` | 3 | `SBI_Function_PastBucketOffset`, `SBI_Line_Value`, `SBI_Line_AggrValue` |
| opt. | `optional/[Table]LineSchemeLineDef.tsv` | 1 | `SBI/Value` – key-figure line ([ch. 5](../05-kpi-line.md)) |

## Format

* UTF-8, tab-separated, CRLF, header row = OMP attribute names. Columns and
  enumeration values are checked against the PLS Attribute table; layouts and
  value formats follow the OMP export layout (Expression, LineSchemeLineDef(+Prop),
  ConflictDef family).
* Expression formulas encode line breaks as the two characters `\n`, as in the
  OMP Expression export.
* **Append / overwrite safe:** every key is new (`SBI*`), existing objects are
  not touched. `LineSchemeLineDefProp.UniqueId` is set to
  `SBI/LagForecast/VersionHistory` (OMP normally generates this id;
  any unique value works the same way as for `ConflictDefGroup.CMMGroupId`).
* **Two layouts:** this folder has business columns plus `PARTITIONID` and
  `APPLICATION`; `full/` has the exact export column layout with system
  columns empty (statistics columns of Expression set to 0). Use whichever
  your upload accepts.

## After the upload

1. Parse the seven Expressions (Expression form → Parse).
2. Check the line `SBI/LagForecast` (ch. 2.3) and its Properties dialog.
3. Open Manage Conflicts once and check the three SBI conflicts.
4. Export to the repository (RepoItem) as usual.

Not included on purpose (client-specific): `ConflictDefFilter` (which items get
alerts – add the client's To-do item filter) and navigation to a dashboard.
