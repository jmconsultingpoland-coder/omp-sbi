# SBI for OMP – build guide

How to configure the Systematic Bias Indicator in an OMP Unison Planner
forecasting (FCT/PLS) environment so planners get:

* **To-do List alerts** per forecast item: *evidence* of bias (\|SBI\| > 1) and
  *tendency* (0.75 < \|SBI\| ≤ 1), ranked by \|SBI\|, with an explanatory extra
  line ("Over-forecast | SBI 1.42 | Bias 18.3% | 12 obs. in 12 buckets");
* **planning view highlighting** of the past buckets the SBI was computed on;
* optionally, an **SBI key-figure line** in the planning view (item and
  aggregated levels).

Maths and tool-neutral design: [`core/docs`](../../core/docs/methodology.md).

## Design principles

1. **One core, thin wrappers.** `SBI_Core` holds all logic and all settings.
   Every conflict, the extra line and the key-figure line call it, so they can
   never disagree.
2. **No dependency on client naming.**
   * Actuals come from `GetSalesHistory` – no line name needed (a sales line can
     be configured instead, e.g. processed history).
   * Buckets come from `GlobalBucketSeries` – no bucket scheme name needed;
     weekly or monthly is detected from the bucket length.
   * The lagged forecast comes from **SBI's own Version History line**
     `SBI/LagForecast`. Its name is fixed by this guide; only its three
     properties (base line, forecast group, number of cycles) are client
     choices. OPAL has no function that reads a saved forecast version without
     such a line, so this is the one object SBI must add.
3. **Everything client-specific is answered once** in the
   [checklist](01-checklist.md) and entered in one place – the SETTINGS block of
   [`upload/build_upload.py`](upload/README.md), which generates **ready-to-upload
   table files for the whole build** (Expressions, lines, conflicts).

## Object map

```mermaid
flowchart LR
  subgraph Inputs
    VH["LineSchemeLineDef<br/>SBI/LagForecast<br/>LineType = Version History Line"]
    VHP["LineSchemeLineDefProp<br/>Line · Forecast group · Number of cycles"]
    SH[("Sales history<br/>GetSalesHistory")]
    BS[("GlobalBucketSeries<br/>past buckets")]
    VHP --> VH
  end

  subgraph Expressions
    TQ[SBI_Function_TQuantile]
    PBO[SBI_Function_PastBucketOffset]
    CORE["SBI_Core<br/>(SETTINGS + logic)"]
    TE[SBI_Conflict_FI_ToDo_Evidence]
    TT[SBI_Conflict_FI_ToDo_Tendency]
    PV[SBI_Conflict_FI_PV]
    XL[SBI_Conflict_FI_ExtraLine]
    LV[SBI_Line_Value]
    LA[SBI_Line_AggrValue]
    TQ --> CORE
    CORE --> TE & TT & PV & XL & LV & LA
    PBO --> LV & LA
  end
  VH --> CORE
  SH --> CORE
  BS --> CORE

  subgraph Conflicts
    GRP["ConflictDefGroup<br/>SBI"]
    CE["ConflictDef SBI_FI_Evidence<br/>UserDefined · ForecastItem"]
    CT["ConflictDef SBI_FI_Tendency<br/>UserDefined · ForecastItem"]
    CP["ConflictDef SBI_FI_PV<br/>PlanningViewCell · Cell"]
    PROP["ConflictDefProperty<br/>To-do list · Conflict overview report ·<br/>PlanningView:ForecastItem · Pyramid:ForecastItem"]
    PAR["ConflictDefParam<br/>ConflictTriggers"]
    FLT["ConflictDefFilter<br/>(optional)"]
    CSS["ColorSubScheme + Range<br/>SBI_Severity"]
    GRP --- CE & CT & CP
    CE & CT & CP --- PROP
    CE & CT & CP --- PAR
    CE & CT --- FLT
    CSS --- CP
  end
  TE --> CE
  TT --> CT
  PV --> CP
  XL --> PROP

  subgraph KPI["Key-figure line (optional)"]
    KL["LineSchemeLineDef SBI/Value<br/>User Defined"]
    LSL[LineSchemeLine] --> LS[LineScheme] --> LSU[LineSchemeUsage] --> TS[TableScheme]
    KL --> LSL
  end
  LV --> KL
  LA --> KL
  VH -. "LineLabels of PV conflict" .-> CP
```

| Object | Records | Created in | Key fields |
|---|---|---|---|
| LineSchemeLineDef | 1 (+1 optional) | [ch. 2](02-version-history-line.md), [ch. 5](05-kpi-line.md) – **upload file** | `SBI/LagForecast` (Version History Line), `SBI/Value` (User Defined) |
| LineSchemeLineDefProp | 1 | ch. 2 – **upload file** | `VersionHistory` = Line, Forecast group, Number of cycles |
| Expression | 6 (+3 optional) | [ch. 3](03-macros.md) – **upload file** | see [`macros/`](macros/README.md) |
| ConflictDefGroup | 1 | [ch. 4](04-conflicts.md) – **upload file** | `SBI` |
| ConflictDef | 3 | ch. 4 – **upload file** | `SBI_FI_Evidence`, `SBI_FI_Tendency`, `SBI_FI_PV` |
| ConflictDefParam | 3 | ch. 4 – **upload file** | `ConflictTriggers` (none) |
| ConflictDefProperty | 65 | ch. 4 – **upload file** | To-do, pyramid, form, PV, overview report |
| ConflictDefFilter | optional | ch. 4 | item scope |
| ColorSubScheme (+Range) | 1 (+2) | ch. 4 | `SBI_Severity` |
| LineSchemeLine / LineScheme / LineSchemeUsage / TableScheme | optional | ch. 5 | add `SBI/Value` to a ForecastItem view |

## Build order

| Step | Chapter | Result |
|---|---|---|
| 1 | [Checklist](01-checklist.md) → SETTINGS in `upload/build_upload.py`, regenerate | all client decisions in one place |
| 1b | Upload the files of [`upload/`](upload/README.md) in the listed order | Expressions, line and conflicts exist |
| 2 | [Version History line](02-version-history-line.md) | `SBI/LagForecast` returns the lagged forecast in past buckets |
| 3 | [Macros](03-macros.md) | 9 Expressions loaded, SETTINGS filled in, `SBI_Core` tested in the console |
| 4 | [Conflicts](04-conflicts.md) – upload [`upload/`](upload/README.md) | SBI alerts in To-do List and planning view |
| 5 | [Key-figure line](05-kpi-line.md) *(optional)* | SBI visible as a line |
| 6 | [Validation & go-live](06-validation.md) | reconciled with the reference, performance checked, exported |

## Sources

OMP manuals: OPAL language reference (GetLineValue(s), GetSalesHistory,
ForecastReferenceBucketSeries, conflict info objects), Technical documentation
(LineSchemeLineDef, LineSchemeLineDefProp, ConflictDef family, CategoryDef,
TableScheme), Conflicts manual (types, Manage Conflicts dialog, triggers,
schemes).
