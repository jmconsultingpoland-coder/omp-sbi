//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   Position of a bucket among the past buckets, counted back from the last one.
//!   [Input]  ArgBucket - bucket of a planning view cell
//!   [Output] Integer - 0 = last past bucket, 1 = the one before, ...;
//!            -1 = not a past bucket (start or future bucket)
//!
//!KEYWORDS:    SBI, Function, Bucket
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Argument Object Bucket ArgBucket;

Integer NofPastBuckets = GlobalBucketSeries.NumberOfPastBuckets;
Integer IndexBucket;

If !ArgBucket Then
   Return -1;
EndIf;

For IndexBucket from NofPastBuckets to 1 by -1
   If GlobalBucketSeries.PastBuckets[IndexBucket].StartDate == ArgBucket.StartDate Then
      Return NofPastBuckets - IndexBucket;
   EndIf;
EndFor;

-1
