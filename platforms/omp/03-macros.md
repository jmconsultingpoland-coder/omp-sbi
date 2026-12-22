# 3. Macros

The library is in [`macros/`](macros/README.md): 9 Expressions, one file each,
file name = ExpressionId.

**Upload route:** `[Table]Expression.tsv` in [`upload/`](upload/README.md)
contains the 7 core Expressions with your SETTINGS already injected
(`optional/` holds the 3 key-figure line macros). After the upload only 3.1's
parse step and the console test in 3.4 remain.

## 3.1 Load

Create the Expressions in this order (an Expression must exist before another
one imports it), then parse each one:

1. `SBI_Function_TQuantile`, `SBI_Function_Band`
2. `SBI_Function_PastBucketOffset`
3. `SBI_Core`
4. `SBI_Conflict_FI_ToDo_Evidence`, `SBI_Conflict_FI_ToDo_Tendency`,
   `SBI_Conflict_FI_PV`, `SBI_Conflict_FI_ExtraLine`
5. *(optional, ch. 5)* `SBI_Line_Value`, `SBI_Line_AggrValue`

## 3.2 The SETTINGS block of `SBI_Core`

The only place in the library with environment-specific values. With the upload route it is
filled by `build_upload.py`; when loading the `.frm` files by hand, edit it
directly:

```
String        CONST_LagForecastLineId = "SBI/LagForecast";   // ch. 2 – keep unless renamed
String        CONST_ActualsLineId     = "";                  // "" = raw sales history
Integer       CONST_WindowBuckets     = 0;                   // 0 = automatic (14 weekly / 12 monthly)
Integer       CONST_SkipBothZero      = 1;
Integer       CONST_SkipZeroForecast  = 1;                   // skip buckets without lag forecast
Float         CONST_Evidence          = 1.0;
Float         CONST_Tendency          = 0.75;
Vector String CONST_ForecastGroups    = [];                  // [] = all forecast groups
```

## 3.3 What the core returns

`SBI_Core(Vector Object ForecastItem, Integer EndOffset)` → `Vector Float`:

| Pos | Value | Pos | Value |
|---|---|---|---|
| 1 | SBI | 5 | Σ forecast |
| 2 | N (observations) | 6 | Σ actuals |
| 3 | Σ D (forecast − actual) | 7 | band: 2 / 1 / 0 / −1 / −2 / 9 (no data) |
| 4 | Σ \|D\| | 8 | buckets in the window |

* one item → item SBI; several items → **pooled** SBI (never an average of item SBIs);
* `EndOffset = 0` → window ends in the last past bucket (used by the conflicts).

## 3.4 Test in the OPAL console

```
Import SBI_Core;
Vector Float R;
R = SBI_Core([LocateForecastItem("<ForecastItemId>")], 0);
Call WriteMessage("SBI " + ToString(R[1]) + "  N " + ToString(R[2]) + "  band " + ToString(R[7]));
1
```

Pick items you expect to be biased and unbiased; the result should match the
Python reference for the same data (ch. 6).
