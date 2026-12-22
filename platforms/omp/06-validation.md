# 6. Validation & go-live

## 6.1 Technical checks

| # | Check | How |
|---|---|---|
| 1 | All Expressions parse (7, or 10 with the optional line) | Expression form → Parse; run static code analysis |
| 2 | Lag line correct | ch. 2.3 – one item, one past bucket, compare with the known forecast of that cycle |
| 3 | Actuals aligned with the window | `GetSalesHistory(Item, StartBucket = -1, EndBucket = -1)` must equal the sales of `GlobalBucketSeries.LastPastBucket` in the planning view. If not, set `CONST_ActualsLineId` to a sales line. |
| 4 | Same unit for forecast and actuals | compare one bucket of `SBI/LagForecast` and of sales in the planning view vs the values the console returns. If they differ, use a sales line (`CONST_ActualsLineId`) |
| 5 | Core result | ch. 3.4 for a few items |
| 6 | Conflicts | To-do List shows evidence/tendency items, ranked by \|SBI\|, extra line readable; PV highlights the window on a leaf |

## 6.2 Reconcile with the reference implementation

1. Pick ~20 **forecast items** (not conflicts) that cover the cases:
   clearly over-forecast, clearly under-forecast, unbiased, intermittent
   (many zero buckets), new (< 9 past buckets of history) and one without
   history. For each item export, per past bucket of the window, the values of
   `SBI Lag Forecast` and of sales history (e.g. planning view export) into a CSV
   `item,category,business,bucket,forecast,actual` (`bucket` = 1…N in time
   order; `category`/`business` = any two grouping levels, used for pooled
   checks). Add the `SBI_Core` console result (SBI, N) per item.
2. Run the reference:
   ```
   cd core
   python -m reference.cli <export.csv> --window <window> --out <outdir>
   ```
3. Compare item SBI and N with the console result of `SBI_Core` (ch. 3.4),
   and the optional line `SBI` on item and node level, with
   `<outdir>/expected_nodes.csv`. Tolerance 1e‑4.

| Symptom | Likely cause |
|---|---|
| all SBI slightly off | t table / df (`Max(1, N−1)`) |
| N too high | both-zero buckets counted (`CONST_SkipBothZero`) |
| many items "under-forecast" with SBI ≈ −1.26 (n = 12) and empty bias | lag forecast is 0 in the window (no stored versions, or forecast kept on other items) – `CONST_SkipZeroForecast = 1`, check history depth |
| node SBI ≠ reference | node SBI averaged instead of pooled |
| everything shifted by one bucket | sales history bucket alignment (6.1 check 3) or wrong *Number of cycles* |

## 6.3 Performance

| Check | Target (agree with the business) |
|---|---|
| To-do List refresh, full scope | acceptable at cycle start |
| Planning view on a leaf with `SBI_FI_PV` active | no visible delay |
| Optional line on the top pyramid node | e.g. < 5 s |

## 6.4 Go-live checklist

- [ ] Checklist (ch. 1) answered and recorded
- [ ] Version History line created and checked
- [ ] SETTINGS in `SBI_Core` filled in, all Expressions parse
- [ ] Technical checks 6.1 passed, reconciliation 6.2 passed
- [ ] Conflicts visible in To-do List and planning view; colours agreed
- [ ] Performance accepted
- [ ] Exported to the repository (RepoItem): Expression, LineSchemeLineDef, LineSchemeLineDefProp, ConflictDef, ConflictDefGroup, ConflictDefProperty, ConflictDefFilter, ColorSubScheme, ColorSubSchemeRange (+ LineSchemeLine / LineScheme / LineSchemeUsage / TableScheme if ch. 5 was used)
- [ ] Planners briefed: meaning of SBI, evidence vs tendency, at least 9 observations
