# 5. SBI key-figure line (optional)

Shows SBI as a line in a ForecastItem planning view: in every past bucket the
SBI of the window ending in that bucket, so planners see the trend. Uses the
same core as the conflicts.

**Upload route:** `upload/optional/[Table]Expression.tsv` and
`upload/optional/[Table]LineSchemeLineDef.tsv` create the macros and the line
of 5.1; only 5.2 (showing the line) stays manual.

## 5.1 Line (LineSchemeLineDef)

| Attribute | Value | Why |
|---|---|---|
| `LineSchemeLineDefId` | `SBI/Value` | |
| `LineSchemeType` | `ForecastItem` | |
| `LineType` | `User Defined` | value from formulas |
| `LineLabel` | `SBI` | |
| `ValueFormula` | `@SBI_Line_Value` | item cell (identifiers `ForecastItem`, `Bucket`) |
| `AggrValueFormula` | `@SBI_Line_AggrValue` | aggregated cell: **pools** all items of the node (identifiers `PyramidNode`, `Bucket`) |
| `TotalColumnFunction` | `LAST` | on aggregated buckets show the latest window, never a sum |
| `NumberFormat` | `2` | |
| `ShowZeroAsBlank` | YES | future buckets stay empty |
| `ValueFormulaCached` | YES | the window is recalculated only when needed |

## 5.2 Show it

| Object | What to do |
|---|---|
| LineSchemeLine | add `SBI/LagForecast` and `SBI/Value` to the planners' ForecastItem line scheme (or a new `SBI` line scheme), next to the sales history line |
| LineScheme / LineSchemeUsage | only if you create a new `SBI` line scheme: `LineSchemeType = ForecastItem`, usage `ObjectInstanceId = *`, `InMenu = YES` |
| TableScheme | only for a dedicated SBI view: `TableSchemeType = ForecastItem`, a bucket horizon with at least the window of **past** buckets, `ReadOnly = YES`, conflicts `SBI_FI_PV` pre-activated |

## 5.3 Performance

At the top pyramid node `SBI_Line_AggrValue` evaluates every item below it for
every visible past bucket. Keep `ValueFormulaCached = YES`, show only the
needed past buckets, and test opening time on the largest node (ch. 6).
