//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   0.975 quantile of the Student t distribution (two-sided 95%).
//!   OPAL has no t-distribution function, so df 1..30 come from a table and
//!   larger df from a Cornish-Fisher expansion (error < 1e-7).
//!   Must stay identical to core/reference/sbi.py (t_quantile_975).
//!   [Input]     ArgDf - degrees of freedom (values < 1 are treated as 1)
//!   [Output]    Float - t(0.975, ArgDf)
//!
//!KEYWORDS:    SBI, Function, Statistics, TQuantile
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!   21-10-2026 - Table built row by row (SCA alignment).
//!

Argument Integer ArgDf;

Vector Float TTable;
Float        Df;
Float        Z;
Float        Result;

// t(0.975, df) for df = 1..30, five values per row
TTable  = [12.706205, 4.302653, 3.182446, 2.776445, 2.570582];
TTable += [2.446912, 2.364624, 2.306004, 2.262157, 2.228139];
TTable += [2.200985, 2.178813, 2.160369, 2.144787, 2.131450];
TTable += [2.119905, 2.109816, 2.100922, 2.093024, 2.085963];
TTable += [2.079614, 2.073873, 2.068658, 2.063899, 2.059539];
TTable += [2.055529, 2.051831, 2.048407, 2.045230, 2.042272];

If ArgDf < 1 Then
   Return TTable[1];
EndIf;

If ArgDf <= Size(TTable) Then
   Return TTable[ArgDf];
EndIf;

// Cornish-Fisher expansion around the normal quantile z(0.975)
Z  = 1.959963984540054;
Df = ToFloat(ArgDf);

Result  = Z;
Result += (Power(Z, 3) + Z) / (4.0 * Df);
Result += (5.0 * Power(Z, 5) + 16.0 * Power(Z, 3) + 3.0 * Z) / (96.0 * Power(Df, 2));
Result += (3.0 * Power(Z, 7) + 19.0 * Power(Z, 5) + 17.0 * Power(Z, 3) - 15.0 * Z) / (384.0 * Power(Df, 3));
Result += (79.0 * Power(Z, 9) + 776.0 * Power(Z, 7) + 1482.0 * Power(Z, 5) - 1920.0 * Power(Z, 3) - 945.0 * Z) / (92160.0 * Power(Df, 4));

Result
