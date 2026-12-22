# 4. Conflicts

Three conflict definitions. **Fastest route: upload the ready-made table files
in [`upload/`](upload/README.md)** (ConflictDefGroup, ConflictDef,
ConflictDefParam, ConflictDefProperty – unique `SBI_` keys, safe for
append/overwrite). The tables below document what those files contain, so the
configuration can also be built or reviewed in *Configuration → Manage
Conflicts…*.

## 4.1 Conflict group (ConflictDefGroup)

| CMMGroupId | Label | SeqNr |
|---|---|---|
| `SBI` | `SBI` | 100 |

## 4.2 Conflict definitions (ConflictDef)

| ConflictDefId | Label | ConflictType | ConflictObjectClassId | ConflictFormula | AutoRefresh |
|---|---|---|---|---|---|
| `SBI_FI_Evidence` | `[F] SBI - evidence of bias` | `UserDefined` | `ForecastItem` | `@SBI_Conflict_FI_ToDo_Evidence` | YES |
| `SBI_FI_Tendency` | `[F] SBI - tendency to bias` | `UserDefined` | `ForecastItem` | `@SBI_Conflict_FI_ToDo_Tendency` | YES |
| `SBI_FI_PV` | `[F] SBI - bias window` | `PlanningViewCell` | `Cell` | `@SBI_Conflict_FI_PV` | NO |

Common: `GroupId = SBI`, `InMenu = YES`, `Precision = 1e-6`, `AsPercentage = NO`.
Colours: Evidence red `(230,57,70)`, Tendency amber `(255,183,3)`, PV orange `(244,146,59)`.
Each conflict also gets one `ConflictDefParam` record `ConflictTriggers` with no triggers.

ViolationValue = \|SBI\| in all three. The direction (over / under) is in the
extra line.

> **Refresh** – SBI only changes when a bucket closes. `AutoRefresh = YES`
> (as used by comparable To-do conflicts) keeps it simple; if the To-do List
> becomes slow, switch to `NO` and refresh at cycle start (*Refresh conflicts*).
> Note: automatic refresh does not drive the To-do List – only triggers or a
> manual refresh do (conflicts manual).

## 4.3 Where the conflicts are shown (ConflictDefProperty)

Set in the Visualization and Report tabs. Stored values:

**`SBI_FI_Evidence` and `SBI_FI_Tendency`**

| VisualizationContext | PropertyType | PropertyValue |
|---|---|---|
| `To-do list` | `VisualizeAs` | `ToDoItem` |
| `To-do list` | `MaxNofToDoItems` | `100` (checklist 9) |
| `To-do list` | `RefreshMode` | `Automatically` |
| `Pyramid:ForecastItem` | `VisualizeAs` | `Icon` (warning icon on the item and its parents) |
| `Conflict overview report` | `IdExp` | e.g. `ForecastItem.ForecastItemId` |
| `Conflict overview report` | `ExtraLine` | `YES` |
| `Conflict overview report` | `ShowExtraLine` | `AsViolation` |
| `Conflict overview report` | `ExtraLineExp` | `@SBI_Conflict_FI_ExtraLine` |
| `Conflict overview report` | `RankingExp` | `abs(ViolationValue)` (most biased first) |
| `Conflict overview report` | `SparklineValueType` / `SparklineValueShowAs` | `PV line` / `Straight line` (line: `SBI Lag Forecast`) |
| `Form:ForecastItem` | `VisualizeAs` / `Attributes` | `Color` / `["ForecastItem.*"]` |
| `Conflict overview report` | `Navigation` | empty – optional: navigation to the client's planning dashboard |

**`SBI_FI_PV`**

| VisualizationContext | PropertyType | PropertyValue |
|---|---|---|
| `PlanningView:ForecastItem` | `VisualizeAs` | `Color` |
| `PlanningView:ForecastItem` | `LineLabels` | `SBI Lag Forecast` (add the actuals line label too if shown) |

The PV conflict only colours cells on a **leaf** (one forecast item selected) –
an item result must not colour aggregate cells.

## 4.4 Multilevel (optional)

A `MultiLevel` conflict `SBI_FI_Severity` with members `SBI_FI_Evidence`
(first) and `SBI_FI_Tendency` lets planners switch both on with one click.
Bands are mutually exclusive, so it adds convenience, not logic.

## 4.5 Scope (ConflictDefFilter, optional)

| ConflictDefId | FilterObjectClassId | FilterFormula |
|---|---|---|
| `SBI_FI_Evidence`, `SBI_FI_Tendency` | `ForecastItem` | expression returning 1 for items to check, e.g. active and plannable |

Prefer the client's existing To-do item filter if there is one.

## 4.6 Severity colours (optional ColorSubScheme)

The upload gives `SBI_FI_PV` one colour. To colour tendency and evidence
differently in the planning view, create `ColorSubSchemeId = SBI_Severity` and
set it in `ConflictDef.ColorSubSchemeId` of `SBI_FI_PV`:

| LowerValue | UpperValue | Color | Preference |
|---|---|---|---|
| 0.75 | 1 | amber | 1 |
| 1 | (empty) | red | 2 |

> **⚠ Verify** – range boundary semantics (inclusive / exclusive) of
> ColorSubSchemeRange; adjust so that exactly 1.0 is amber.

## 4.7 Conflict scheme (optional)

`ConflictScheme = SBI` with the elements `SBI_FI_Evidence`, `SBI_FI_Tendency`,
`SBI_FI_PV`, no horizon (the core chooses the buckets itself).

## 4.8 Export

Export to the repository (RepoItem): `ConflictDef`, `ConflictDefGroup`,
`ConflictDefProperty`, `ConflictDefFilter`, `ConflictScheme`,
`ConflictSchemeElem`, `ColorSubScheme`, `ColorSubSchemeRange`.
