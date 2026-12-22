# <Platform> – SBI build guide (template)

Copy this folder to `platforms/<platform>/` and fill in each section by mapping
the [implementation blueprint](../../core/docs/implementation-blueprint.md) to
platform objects.

1. **Prerequisites** – where the lagged forecast (C1) and actuals (C2) live; parameters.
2. **Calculation logic** – formulas / scripts for Layer 1–4 measures.
3. **Key figures / measures** – leaf measures with SUM aggregation, node-level ratio measures.
4. **Planner views** – hierarchy view, item ranking, exceptions, trend, SBIwpc.
5. **Alerts** – the five alerts of blueprint §4, severity combination, work list.
6. **Colours / classification** – band colouring, item classification by band.
7. **Validation** – reconciliation with `core/reference` (blueprint §7), performance, go-live.

Add the platform column to the mapping table in blueprint §8.
