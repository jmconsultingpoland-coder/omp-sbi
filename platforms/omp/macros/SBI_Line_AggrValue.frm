//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   AggrValueFormula of the optional SBI key-figure line (aggregated cell in a
//!   ForecastItem planning view). Pools all forecast items of the pyramid node -
//!   SBI is NOT additive and must never be summed from item values.
//!   Identifiers: PyramidNode, Bucket.
//!   Performance: evaluates every item below the node; keep ValueFormulaCached = YES.
//!
//!KEYWORDS:    SBI, Line, KeyFigure, PyramidNode, Aggregated
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Import SBI_Core;
Import SBI_Function_PastBucketOffset;

Vector Object ForecastItem MyForecastItems;
Vector Float               MyResult;
Integer                    EndOffset;

EndOffset = SBI_Function_PastBucketOffset(Bucket);
If EndOffset < 0 Then
   Return 0.0;
EndIf;

MyForecastItems = PyramidNodeGetObjects(PyramidNode);
MyResult        = SBI_Core(MyForecastItems, EndOffset);

MyResult[1]
