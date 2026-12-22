"""Build the OMP upload files (tab-separated, CRLF) for the complete SBI build.

Usage (from this folder):
    python build_upload.py            # minimal layout: business columns + PARTITIONID/APPLICATION
    python build_upload.py --full     # full export layout (system columns present) in ./full/
    python build_upload.py --out DIR  # write to DIR instead - use this for client-specific runs
                                      # so the repository keeps its neutral defaults

All client decisions (checklist, chapter 1) are made in the SETTINGS block
below - nowhere else. The script injects them into the SBI_Core Expression and
into the Version History line, so the repository macros keep neutral defaults.

Upload order (core):      Expression, LineSchemeLineDef, LineSchemeLineDefProp,
                          ConflictDefGroup, ConflictDef, ConflictDefParam,
                          ConflictDefProperty
Optional key-figure line: optional/Expression, optional/LineSchemeLineDef

Column names and value formats follow the OMP export layout. Every key is unique
(SBI*), so an append/overwrite upload never touches existing objects.
"""
import os
import re
import sys

# ===========================================================================
# SETTINGS - client decisions (checklist, chapter 1)
# ===========================================================================
# Version History line (checklist 1-3)
FORECAST_GROUP = "Consensus"                 # forecast group of the saved versions
BASE_LINE = "Tot. Validated Forecast"        # or "Tot. Base Forecast"
NOF_CYCLES = 1                               # lag: 1 = forecast made 1 cycle before

# SBI_Core settings (checklist 4-7)
ACTUALS_LINE_ID = ""                         # "" = raw sales history (GetSalesHistory)
WINDOW_BUCKETS = 0                           # 0 = automatic (14 weekly / 12 monthly), never < 9
SKIP_BOTH_ZERO = 1                           # 1 = buckets with forecast 0 and actuals 0 are skipped
SKIP_ZERO_FORECAST = 1                       # 1 = buckets with lag forecast 0 (= no version stored) are skipped
EVIDENCE = 1.0
TENDENCY = 0.75
RUN_IN_FORECAST_GROUPS = []                  # [] = all; e.g. ["Consensus"]

# Conflicts (checklist 9) and naming
MAX_TODO_ITEMS = 100
GROUP_ID = "SBI"                             # CMMGroupId - any value; users see the label
GROUP_LABEL = "SBI"
GROUP_SEQNR = 100
COLOR_EVIDENCE = "(230,57,70)"               # red
COLOR_TENDENCY = "(255,183,3)"               # amber
COLOR_PV = "(244,146,59)"                    # orange
TODO_ID_EXPRESSION = "ForecastItem.ForecastItemId"

# Fixed names used by the macros - change only together with the macros
LAG_LINE_ID = "SBI/LagForecast"
LAG_LINE_LABEL = "SBI Lag Forecast"
VALUE_LINE_ID = "SBI/Value"
VALUE_LINE_LABEL = "SBI"
ID_EVIDENCE = "SBI_FI_Evidence"
ID_TENDENCY = "SBI_FI_Tendency"
ID_PV = "SBI_FI_PV"
PARTITION_ID = "common"
APPLICATION = "PLS"
# ===========================================================================

HERE = os.path.dirname(os.path.abspath(__file__))
MACRO_DIR = os.environ.get("SBI_MACRO_DIR", os.path.join(HERE, "..", "macros"))

CORE_MACROS = ["SBI_Function_TQuantile", "SBI_Function_Band", "SBI_Core", "SBI_Conflict_FI_ToDo_Evidence",
               "SBI_Conflict_FI_ToDo_Tendency", "SBI_Conflict_FI_PV",
               "SBI_Conflict_FI_ExtraLine"]
OPTIONAL_MACROS = ["SBI_Function_PastBucketOffset", "SBI_Line_Value", "SBI_Line_AggrValue"]

SYSTEM = ["COMMENTS", "DataOrigin", "ObjectStatus", "SID", "SOURCE", "TXID"]

LAYOUT = {
    "Expression": {
        "full": ["ExpressionName", "Formula", "InvocationCount", "FailureCount", "SuccessCount",
                 "CPUTime", "MinCPUTime", "MaxCPUTime", "COMMENTS", "APPLICATION", "MaxRealTime",
                 "MinRealTime", "ObjectStatus", "PARTITIONID", "RealTime", "SID", "SOURCE", "TXID"],
        "internal": ["InvocationCount", "FailureCount", "SuccessCount", "CPUTime", "MinCPUTime",
                     "MaxCPUTime", "MaxRealTime", "MinRealTime", "RealTime"],
        "full_defaults": {"InvocationCount": "0", "FailureCount": "0", "SuccessCount": "0",
                          "CPUTime": "0", "MinCPUTime": "0", "MaxCPUTime": "0",
                          "MaxRealTime": "0", "MinRealTime": "0", "RealTime": "0"},
    },
    "LineSchemeLineDef": {
        "full": ["LineSchemeLineDefId", "LineSchemeType", "SplitLineSchemeLineDefId", "LineType",
                 "LineLabel", "ValueFormula", "ValueType", "AggrValueFormula", "AggrFunction",
                 "TotalColumnFunction", "MacroAfterEdit", "MacroDefineEdit", "AggrMacroAfterEdit",
                 "AggrMacroDefineEdit", "ColorBarColorSubSchemeId", "DetermineZeroPrecision",
                 "NumberFormat", "ShowZeroAsBlank", "COMMENTS", "DataOrigin", "APPLICATION",
                 "ApplyCurrencyConversion", "LineDefsWithThisAsOriLineDef", "ObjectStatus",
                 "PARTITIONID", "PastDataDefinition", "PastLineSchemeLineDefId", "Properties",
                 "SID", "SOURCE", "TotLineSchemeLineDefId", "TXID", "ValueFormulaCached"],
        "internal": ["LineDefsWithThisAsOriLineDef", "Properties", "TotLineSchemeLineDefId"],
    },
    "LineSchemeLineDefProp": {
        "full": ["UniqueId", "COMMENTS", "LineSchemeLineDefId", "PARTITIONID", "PropertyType",
                 "PropertyValue", "APPLICATION", "ObjectStatus", "SID", "SOURCE", "TXID"],
    },
    "ConflictDefGroup": {
        "full": ["CMMGroupId", "COMMENTS", "DataOrigin", "Label", "PARTITIONID", "SeqNr",
                 "APPLICATION", "ObjectStatus", "SID", "SOURCE", "TXID"],
    },
    "ConflictDef": {
        "full": ["ConflictDefId", "AsPercentage", "AutoRefresh", "Color", "ColorSubSchemeId",
                 "Comments", "ConflictFormula", "ConflictObjectClassId", "ConflictType",
                 "DataOrigin", "GroupId", "InMenu", "Label", "Modifiable", "PARTITIONID",
                 "Permissions", "Precision", "PrecisionAsPercentage", "SeqNr", "Translate",
                 "APPLICATION", "ObjectStatus", "SID", "SOURCE", "TXID",
                 "ConflictDefFilters", "ConflictDefParams", "ConflictDefProperties"],
        "internal": ["ConflictDefFilters", "ConflictDefParams", "ConflictDefProperties"],
    },
    "ConflictDefParam": {
        "full": ["ConflictDefId", "ParamType", "COMMENTS", "DataOrigin", "ParamValue",
                 "PARTITIONID", "APPLICATION", "ObjectStatus", "SID", "SOURCE", "TXID"],
    },
    "ConflictDefProperty": {
        "full": ["ConflictDefId", "PropertyType", "VisualizationContext", "COMMENTS",
                 "DataOrigin", "PARTITIONID", "PropertyValue", "APPLICATION",
                 "ObjectStatus", "SID", "SOURCE", "TXID"],
    },
}


# ---------------------------------------------------------------------------
# Expressions
# ---------------------------------------------------------------------------
def opal_vector(values):
    return "[" + ", ".join('"' + v + '"' for v in values) + "]"


CORE_SETTINGS = {
    "CONST_LagForecastLineId": f'"{LAG_LINE_ID}"',
    "CONST_ActualsLineId": f'"{ACTUALS_LINE_ID}"',
    "CONST_WindowBuckets": str(int(WINDOW_BUCKETS)),
    "CONST_SkipBothZero": str(int(SKIP_BOTH_ZERO)),
    "CONST_SkipZeroForecast": str(int(SKIP_ZERO_FORECAST)),
    "CONST_Evidence": repr(float(EVIDENCE)),
    "CONST_Tendency": repr(float(TENDENCY)),
    "CONST_ForecastGroups": opal_vector(RUN_IN_FORECAST_GROUPS),
}


def read_macro(name):
    with open(os.path.join(MACRO_DIR, name + ".frm"), encoding="utf-8") as fh:
        text = fh.read().replace("\r\n", "\n").rstrip() + "\n"
    if name == "SBI_Core":
        for const, value in CORE_SETTINGS.items():
            pattern = re.compile(r"^(\s*(?:String|Integer|Float|Vector String)\s+" + const
                                 + r"\s*=(?!=)\s*)([^;]*)(;)", re.M)
            text, count = pattern.subn(lambda m: m.group(1) + value + m.group(3), text)
            if count != 1:
                raise ValueError(f"SBI_Core: setting {const} found {count} times")
    if "\t" in text or "\\" in text:
        raise ValueError(f"{name}: tabs or backslashes are not supported in the export format")
    return text.replace("\n", "\\n")          # OMP export encodes line breaks as \n


def expression_rows(names):
    return [{"ExpressionName": n, "Formula": read_macro(n)} for n in names]


# ---------------------------------------------------------------------------
# Lines
# ---------------------------------------------------------------------------
LAG_LINE = {
    "LineSchemeLineDefId": LAG_LINE_ID, "LineSchemeType": "ForecastItem",
    "LineType": "Version History Line", "LineLabel": LAG_LINE_LABEL, "ValueType": "Float",
    "AggrFunction": "SUM", "TotalColumnFunction": "SUM", "ShowZeroAsBlank": "YES",
    "ApplyCurrencyConversion": "NO", "PastDataDefinition": "DEFAULT", "ValueFormulaCached": "NO",
}
LAG_LINE_PROP = {
    "UniqueId": LAG_LINE_ID + "/VersionHistory", "LineSchemeLineDefId": LAG_LINE_ID,
    "PropertyType": "VersionHistory",
    "PropertyValue": f"SHV1|BaseLineDefId={BASE_LINE}|ForecastGroupId={FORECAST_GROUP}|NofCycles={int(NOF_CYCLES)}",
}
VALUE_LINE = {
    "LineSchemeLineDefId": VALUE_LINE_ID, "LineSchemeType": "ForecastItem",
    "LineType": "User Defined", "LineLabel": VALUE_LINE_LABEL, "ValueType": "Float",
    "ValueFormula": "@SBI_Line_Value", "AggrValueFormula": "@SBI_Line_AggrValue",
    "AggrFunction": "SUM", "TotalColumnFunction": "LAST", "NumberFormat": "2",
    "ShowZeroAsBlank": "YES", "ApplyCurrencyConversion": "NO", "PastDataDefinition": "DEFAULT",
    "ValueFormulaCached": "YES",
}


# ---------------------------------------------------------------------------
# Conflicts
# ---------------------------------------------------------------------------
def conflict(cid, label, ctype, objclass, formula, color, seqnr, autorefresh, comment):
    return {"ConflictDefId": cid, "AsPercentage": "NO", "AutoRefresh": autorefresh,
            "Color": color, "ColorSubSchemeId": "", "Comments": comment,
            "ConflictFormula": formula, "ConflictObjectClassId": objclass,
            "ConflictType": ctype, "GroupId": GROUP_ID, "InMenu": "YES", "Label": label,
            "Modifiable": "NO", "Permissions": "", "Precision": "1e-6",
            "PrecisionAsPercentage": "NO", "SeqNr": str(seqnr), "Translate": "NO"}


CONFLICTS = [
    conflict(ID_EVIDENCE, "[F] SBI - evidence of bias", "UserDefined", "ForecastItem",
             "@SBI_Conflict_FI_ToDo_Evidence", COLOR_EVIDENCE, 1, "YES",
             "Systematic Bias Indicator |SBI| > evidence threshold (omp-sbi)"),
    conflict(ID_TENDENCY, "[F] SBI - tendency to bias", "UserDefined", "ForecastItem",
             "@SBI_Conflict_FI_ToDo_Tendency", COLOR_TENDENCY, 2, "YES",
             "Systematic Bias Indicator between tendency and evidence threshold (omp-sbi)"),
    conflict(ID_PV, "[F] SBI - bias window", "PlanningViewCell", "Cell",
             "@SBI_Conflict_FI_PV", COLOR_PV, 3, "NO",
             "Highlights the SBI calculation window on a forecast item (omp-sbi)"),
]

NO_TRIGGERS = '{"ObjectAttributeTriggers":[],"TimeQuantityModelTriggers":[],"_FormatVersion":1}'
PARAMS = [{"ConflictDefId": c["ConflictDefId"], "ParamType": "ConflictTriggers",
           "ParamValue": NO_TRIGGERS} for c in CONFLICTS]

REPORT = "Conflict overview report"
SPARKLINE = [
    ("SparklineColumnMargin", "0"), ("SparklineColumnVisMode", "1"),
    ("SparklineLineNegatives", "NO"), ("SparklineMinRefValueEnabled", "YES"),
    ("SparklineMinRefValueType", "PV line"), ("SparklineRefValueEnabled", "YES"),
    ("SparklineRefValueType", "PV line"), ("SparklineType", ""),
    ("SparklineValueShowAs", "Straight line"), ("SparklineValueType", "PV line"),
]


def props(cid, items):
    return [{"ConflictDefId": cid, "VisualizationContext": c, "PropertyType": t,
             "PropertyValue": v} for c, t, v in items]


def todo_properties(cid):
    return props(cid, [
        ("To-do list", "VisualizeAs", "ToDoItem"),
        ("To-do list", "MaxNofToDoItems", str(MAX_TODO_ITEMS)),
        ("To-do list", "RefreshMode", "Automatically"),
        ("Pyramid:ForecastItem", "VisualizeAs", "Icon"),
        ("Form:ForecastItem", "VisualizeAs", "Color"),
        ("Form:ForecastItem", "Attributes", '["ForecastItem.*"]'),
        (REPORT, "IdExp", TODO_ID_EXPRESSION),
        (REPORT, "DescriptionExp", ""),
        (REPORT, "ExtraLine", "YES"),
        (REPORT, "ShowExtraLine", "AsViolation"),
        (REPORT, "ExtraLineExp", "@SBI_Conflict_FI_ExtraLine"),
        (REPORT, "RankingExp", "abs(ViolationValue)"),
        (REPORT, "Navigation", ""),
    ] + [(REPORT, t, v) for t, v in SPARKLINE])


def pv_properties(cid):
    return props(cid, [
        ("PlanningView:ForecastItem", "VisualizeAs", "Color"),
        ("PlanningView:ForecastItem", "VisualizeOn", ""),
        ("PlanningView:ForecastItem", "LineLabels", LAG_LINE_LABEL),
        (REPORT, "IdExp", "''"),
        (REPORT, "DescriptionExp", "''"),
        (REPORT, "ExtraLine", "NO"),
        (REPORT, "ShowExtraLine", "Expanded"),
        (REPORT, "RankingExp", "abs(ViolationValue)"),
        (REPORT, "Navigation", ""),
    ] + [(REPORT, t, v) for t, v in SPARKLINE])


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
def columns(table, full):
    spec = LAYOUT[table]
    if full:
        return spec["full"]
    drop = set(SYSTEM) | set(spec.get("internal", []))
    return [c for c in spec["full"] if c not in drop]


def write(folder, table, rows, full, base_dir=HERE):
    spec = LAYOUT[table]
    cols = columns(table, full)
    lines = ["\t".join(cols)]
    for row in rows:
        values = {"PARTITIONID": PARTITION_ID, "APPLICATION": APPLICATION}
        if full:
            values.update(spec.get("full_defaults", {}))
        values.update(row)
        unknown = set(row) - set(spec["full"])
        if unknown:
            raise ValueError(f"{table}: unknown columns {unknown}")
        cells = [values.get(c, "") for c in cols]
        if any(("\t" in v) or ("\n" in v) or ("\r" in v) for v in cells):
            raise ValueError(f"{table}: tab or line break in a value")
        lines.append("\t".join(cells))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"[Table]{table}.tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(lines) + "\r\n")
    print(f"{os.path.relpath(path, base_dir)}: {len(rows)} rows, {len(cols)} columns")


def main(full=False, base=HERE):
    if WINDOW_BUCKETS and WINDOW_BUCKETS < 9:
        print("WARNING: WINDOW_BUCKETS < 9 - an item can never reach |SBI| > 1")
    out = os.path.join(base, "full") if full else base
    write(out, "Expression", expression_rows(CORE_MACROS), full, base)
    write(out, "LineSchemeLineDef", [LAG_LINE], full, base)
    write(out, "LineSchemeLineDefProp", [LAG_LINE_PROP], full, base)
    write(out, "ConflictDefGroup", [{"CMMGroupId": GROUP_ID, "Label": GROUP_LABEL,
                                     "SeqNr": str(GROUP_SEQNR)}], full, base)
    write(out, "ConflictDef", CONFLICTS, full, base)
    write(out, "ConflictDefParam", PARAMS, full, base)
    write(out, "ConflictDefProperty", todo_properties(ID_EVIDENCE) + todo_properties(ID_TENDENCY)
          + pv_properties(ID_PV), full, base)
    opt = os.path.join(out, "optional")
    write(opt, "Expression", expression_rows(OPTIONAL_MACROS), full, base)
    write(opt, "LineSchemeLineDef", [VALUE_LINE], full, base)


if __name__ == "__main__":
    args = sys.argv[1:]
    target = HERE
    if "--out" in args:
        target = os.path.abspath(args[args.index("--out") + 1])
    main(full="--full" in args, base=target)
