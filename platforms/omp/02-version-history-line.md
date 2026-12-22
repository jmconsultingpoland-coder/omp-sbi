# 2. The SBI Version History line

SBI reads the lagged forecast from its own line. Creating it under a fixed name
keeps every macro identical across clients.

**Upload route:** `[Table]LineSchemeLineDef.tsv` and
`[Table]LineSchemeLineDefProp.tsv` from [`upload/`](upload/README.md) create
both records below (steps 2.1 and 2.2); then go straight to the check in 2.3.

## 2.1 Create the line (LineSchemeLineDef form)

| Attribute | Value |
|---|---|
| `LineSchemeLineDefId` | `SBI/LagForecast` |
| `LineSchemeType` | `ForecastItem` |
| `LineType` | `Version History Line` |
| `LineLabel` | `SBI Lag Forecast` (no commas – the label is used in conflict `LineLabels`) |
| `ShowZeroAsBlank` | YES |

## 2.2 Set the properties (right click → Properties)

The *Version history* dialog stores **one** LineSchemeLineDefProp record,
`PropertyType = VersionHistory`, with the three fields packed in one value:
`SHV1|BaseLineDefId=<Line>|ForecastGroupId=<Forecast group>|NofCycles=<n>`.

| Dialog field | Value from checklist |
|---|---|
| Line | answer 2, e.g. `Tot. Validated Forecast` |
| Forecast group | answer 1, e.g. `Consensus` |
| Number of cycles | answer 3, e.g. `1` for lag 1 |

"Number of cycles" is rolling: in every past bucket the line shows the version
saved that many cycles before that bucket's cycle.

## 2.3 Check

Add the line to any ForecastItem planning view (temporarily) and open one item
with history:

* past buckets show values; future buckets may be empty – SBI only uses past buckets;
* compare one past bucket with the forecast you remember from the cycle *lag*
  buckets earlier (or with an existing client lag line, if any).

Or in the OPAL console:

```
GetLineValues("SBI/LagForecast", LocateForecastItem("<ForecastItemId>"),
              GlobalBucketSeries.FirstPastBucket, GlobalBucketSeries.LastPastBucket)
```

> **⚠ Verify** – whether the line must be part of a line scheme loaded in the
> session for `GetLineValues` to return values. If yes, add it (hidden) to the
> SBI line scheme of ch. 5 or to the planners' standard line scheme.
