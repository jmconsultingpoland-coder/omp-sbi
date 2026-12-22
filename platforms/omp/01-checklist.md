# 1. Checklist – decide before you build

Answer these once with the business. All answers go into the **SETTINGS block of
[`upload/build_upload.py`](upload/README.md)**, which generates every upload file
(the last column says what the setting controls).

| # | Question | Typical answer | Setting → controls |
|---|---|---|---|
| 1 | Which **forecast group** is monitored for bias? | `Consensus` | `FORECAST_GROUP` → Version History line; optionally `RUN_IN_FORECAST_GROUPS` → `CONST_ForecastGroups` in `SBI_Core` |
| 2 | Which **forecast line** is the "plan" to judge? | `Tot. Validated Forecast` (final plan) or `Tot. Base Forecast` (statistical) | `BASE_LINE` → Version History line |
| 3 | Which **lag**? (how many cycles before the bucket the forecast was made) | 1 (monthly) / 4 (weekly) | `NOF_CYCLES` → Version History line (lag 1 = 1 cycle) |
| 4 | Which **actuals**? | raw sales history | `ACTUALS_LINE_ID` → `CONST_ActualsLineId` ("" = raw via `GetSalesHistory`, or the id of a sales line) |
| 5 | **Window** length in buckets | automatic: 14 weekly / 12 monthly | `WINDOW_BUCKETS` → `CONST_WindowBuckets` (0 = automatic, never < 9) |
| 6 | Count buckets with forecast = 0 and actuals = 0? | no | `SKIP_BOTH_ZERO` → `CONST_SkipBothZero` |
| 6b | Count buckets where the lag forecast is 0? A Version History line shows 0 also when no version was stored (history shorter than the window, new items). | no – skip them | `SKIP_ZERO_FORECAST` → `CONST_SkipZeroForecast` |
| 7 | Thresholds | 1.0 / 0.75 | `EVIDENCE`, `TENDENCY` → `SBI_Core` |
| 8 | Which items get alerts? | active, plannable items | not generated – ConflictDefFilter in the dialog (ch. 4.5) |
| 9 | Maximum number of To-do items per conflict | 100 | `MAX_TODO_ITEMS` → ConflictDefProperty |

## Notes

* **One Version History line = one lag and one forecast group.** To monitor two
  lags (e.g. lag 1 and lag 3), duplicate the line (`SBI/LagForecast3`), the
  core (`SBI_Core_Lag3`) and its wrappers. Keep one profile until the first one
  is accepted by planners.
* The **window must contain at least 9 buckets**: with fewer observations an
  item can never reach \|SBI\| > 1 (methodology §5).
* The **history must exist**: a Version History line only returns values for
  cycles that were saved. Check how many past cycles are stored before go-live
  (show the line on past buckets). With fewer than 9 stored cycles no item can
  reach *evidence*, with fewer than 6 not even *tendency* (methodology §5).
