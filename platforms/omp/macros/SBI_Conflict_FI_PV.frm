//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   Planning view cell conflict for SBI at FORECAST ITEM level. Calls the same
//!   core as the To-do conflicts, so the two cannot disagree.
//!
//!   Highlights the cells of the calculation window (the past buckets SBI was
//!   computed on) when the item shows a tendency or evidence of bias.
//!   ViolationValue = |SBI|, so a ColorSubScheme on the ConflictDef can colour
//!   0.75-1 amber and > 1 red.
//!
//!   Only on a leaf node (exactly one forecast item selected). On aggregate levels
//!   nothing is highlighted - an item-level result must not colour aggregate cells.
//!
//!   ConflictDef: ConflictObjectClassId = Cell, ConflictType = PlanningViewCell,
//!                LineLabels = the SBI Version History line (and/or actuals line).
//!
//!KEYWORDS:    SBI, Conflict, ForecastItem, PV, PlanningViewCell
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Import SBI_Core;

Vector Object ForecastItem MyForecastItems;
Vector Float               MyResult;
Integer                    NofPastBuckets = GlobalBucketSeries.NumberOfPastBuckets;
Integer                    FirstIndex;

If NofPastBuckets < 1 Then
   Return 0.0;
EndIf;

// Future buckets are never highlighted.
If Cell.Bucket.StartDate > GlobalBucketSeries.LastPastBucket.StartDate Then
   Return 0.0;
EndIf;

MyForecastItems = PyramidNodeGetObjects(SelectedPyramidNode);
If Size(MyForecastItems) != 1 Then
   Return 0.0;
EndIf;

MyResult = SBI_Core(MyForecastItems, 0);

// [7] = band; 0 = no bias, 9 = no data
If MyResult[7] == 0.0 or MyResult[7] == 9.0 Then
   Return 0.0;
EndIf;

// [8] = number of buckets in the window
FirstIndex = Max(1, NofPastBuckets - ToInteger(MyResult[8]) + 1);
If Cell.Bucket.StartDate < GlobalBucketSeries.PastBuckets[FirstIndex].StartDate Then
   Return 0.0;
EndIf;

Abs(MyResult[1])
