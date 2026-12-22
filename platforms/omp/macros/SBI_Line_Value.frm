//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   ValueFormula of the optional SBI key-figure line (ForecastItem planning view,
//!   non-aggregated cell). Shows, in every past bucket, the SBI of the window that
//!   ends in that bucket. Future buckets stay empty (0, ShowZeroAsBlank = YES).
//!   Identifiers: ForecastItem, Bucket.
//!
//!KEYWORDS:    SBI, Line, KeyFigure, ForecastItem
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Import SBI_Core;
Import SBI_Function_PastBucketOffset;

Vector Float MyResult;
Integer      EndOffset;

EndOffset = SBI_Function_PastBucketOffset(Bucket);
If EndOffset < 0 Then
   Return 0.0;
EndIf;

MyResult = SBI_Core([ForecastItem], EndOffset);

MyResult[1]
