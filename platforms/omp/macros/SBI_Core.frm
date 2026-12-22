//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   Core evaluation of the Systematic Bias Indicator. Owns ALL SBI logic and ALL
//!   settings, so the To-do conflicts, the planning view conflict, the extra line
//!   and the optional key-figure line cannot disagree.
//!
//!   For the given forecast items it compares, per past bucket of the calculation
//!   window, the lagged forecast (SBI Version History line) with the actuals and
//!   pools the deviations D = Forecast - Actual over items and buckets:
//!
//!      SBI = Sum(D) * SquareRoot(2N/PI) / (Sum|D| * t(0.975, Max(1, N-1)))
//!
//!   SBI > 1 = evidence of over-forecasting, < -1 = evidence of under-forecasting,
//!   0.75..1 = tendency. Methodology: core/docs/methodology.md.
//!
//!   [Input]
//!      ArgForecastItems - items to pool; one item for item-level SBI, all items
//!                         of a pyramid node for node-level SBI
//!      ArgEndOffset     - 0 = window ends in the last past bucket,
//!                         k = window ends k buckets earlier (key-figure line)
//!   [Output] Vector Float, positions:
//!      [1] SBI          [2] N (observations)   [3] Sum D       [4] Sum |D|
//!      [5] Sum forecast [6] Sum actuals         [7] Band        [8] Window buckets
//!      Band: 2 over-evidence, 1 over-tendency, 0 no bias, -1 under-tendency,
//!            -2 under-evidence, 9 no data (N = 0 or Sum|D| = 0)
//!   [Exception] none - invalid input returns band 9
//!
//!   Called by: SBI_Conflict_FI_ToDo_Evidence, SBI_Conflict_FI_ToDo_Tendency,
//!              SBI_Conflict_FI_PV, SBI_Conflict_FI_ExtraLine,
//!              SBI_Line_Value, SBI_Line_AggrValue
//!
//!KEYWORDS:    SBI, Core, Shared, Conflict, Bias, VersionHistory
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!   21-10-2026 - Band mapping moved to SBI_Function_Band (SCA cyclomatic complexity).
//!   21-10-2026 - CONST_SkipZeroForecast: buckets without lag forecast are skipped
//!                (a stored version can be missing for part of the window).
//!

Import SBI_Function_TQuantile;
Import SBI_Function_Band;

Argument Vector Object ForecastItem ArgForecastItems;
Argument Integer                    ArgEndOffset;

Object ForecastItem MyForecastItem;
Object Bucket       MyFromBucket;
Object Bucket       MyToBucket;
Vector Float        FcstVec;
Vector Float        ActVec;
Vector Float        Result;
Integer             NofPastBuckets = GlobalBucketSeries.NumberOfPastBuckets;
Integer             WindowBuckets;
Integer             FirstIndex;
Integer             LastIndex;
Integer             IndexBucket;
Integer             Band = 9;
Float               N       = 0.0;
Float               SumD    = 0.0;
Float               SumAbsD = 0.0;
Float               SumF    = 0.0;
Float               SumA    = 0.0;
Float               Deviation;
Float               Sbi     = 0.0;

// ---------------------------------------------------------------------------
// SETTINGS - the only environment-specific values of the whole SBI build.
// Values are injected by platforms/omp/upload/build_upload.py (checklist,
// chapter 1). When loading this file by hand, edit them here.
// ---------------------------------------------------------------------------
// Version History line created for SBI (chapter 2). Its properties carry the
// forecast group, the base line and the lag (Number of cycles).
String        CONST_LagForecastLineId = "SBI/LagForecast";
// Actuals. "" = raw sales history via GetSalesHistory (no line needed).
// Otherwise the LineSchemeLineDefId of a sales line, e.g. a processed history line.
String        CONST_ActualsLineId     = "";
// Window length in buckets. 0 = automatic: 14 for weekly (or shorter) buckets,
// 12 otherwise. Never below 9 - an item needs 9 observations to reach |SBI| > 1.
Integer       CONST_WindowBuckets     = 0;
// 1 = buckets with forecast 0 AND actuals 0 are not observations.
Integer       CONST_SkipBothZero      = 1;
// 1 = buckets with lag forecast 0 are not observations. A Version History line
// returns 0 both for "forecast was 0" and for "no version stored for that cycle"
// (history shorter than the window, new items); counting those would flag every
// item with sales as under-forecast.
Integer       CONST_SkipZeroForecast  = 1;
// Band thresholds.
Float         CONST_Evidence          = 1.0;
Float         CONST_Tendency          = 0.75;
// Forecast groups in which SBI is evaluated. [] = all groups.
Vector String CONST_ForecastGroups    = [];
// ---------------------------------------------------------------------------

Result = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 9.0, 0.0];

If Size(ArgForecastItems) == 0 or NofPastBuckets < 1 Then
   Return Result;
EndIf;

If Size(CONST_ForecastGroups) > 0 Then
   If NOT(GetCurrentForecastGroupId() in CONST_ForecastGroups) Then
      Return Result;
   EndIf;
EndIf;

// Window: buckets FirstIndex..LastIndex of the past buckets (ascending, last = most recent)
If CONST_WindowBuckets > 0 Then
   WindowBuckets = CONST_WindowBuckets;
ElIf GlobalBucketSeries.LastPastBucket.Duration <= 8 * 86400 Then
   WindowBuckets = 14;
Else
   WindowBuckets = 12;
EndIf;

LastIndex = NofPastBuckets - ArgEndOffset;
If LastIndex < 1 Then
   Return Result;
EndIf;
FirstIndex    = Max(1, LastIndex - WindowBuckets + 1);
WindowBuckets = LastIndex - FirstIndex + 1;
MyFromBucket  = GlobalBucketSeries.PastBuckets[FirstIndex];
MyToBucket    = GlobalBucketSeries.PastBuckets[LastIndex];

For MyForecastItem in ArgForecastItems :ItemLoop
   If !MyForecastItem Then
      Continue ItemLoop;
   EndIf;

   FcstVec = GetLineValues(CONST_LagForecastLineId, MyForecastItem, MyFromBucket, MyToBucket);

   // Reference bucketing: -1 is the last past bucket.
   If CONST_ActualsLineId == "" Then
      ActVec = GetSalesHistory(MyForecastItem, StartBucket = -(ArgEndOffset + WindowBuckets), EndBucket = -(ArgEndOffset + 1));
   Else
      ActVec = GetLineValues(CONST_ActualsLineId, MyForecastItem, MyFromBucket, MyToBucket);
   EndIf;

   // Both series must cover the same buckets; skip the item otherwise.
   If Size(FcstVec) != Size(ActVec) Then
      #debug Call WriteMessage("SBI_Core: bucket mismatch for " + MyForecastItem.ForecastItemId, MESSAGE_DEBUG, Module = "SBI");
      Continue ItemLoop;
   EndIf;

   For IndexBucket from 1 to Size(FcstVec) :BucketLoop
      If CONST_SkipBothZero == 1 and FcstVec[IndexBucket] == 0.0 and ActVec[IndexBucket] == 0.0 Then
         Continue BucketLoop;
      EndIf;
      If CONST_SkipZeroForecast == 1 and FcstVec[IndexBucket] == 0.0 Then
         Continue BucketLoop;
      EndIf;
      Deviation = FcstVec[IndexBucket] - ActVec[IndexBucket];
      N       += 1.0;
      SumD    += Deviation;
      SumAbsD += Abs(Deviation);
      SumF    += FcstVec[IndexBucket];
      SumA    += ActVec[IndexBucket];
   EndFor;
EndFor;

// SBI and band. Undefined (no observations or perfect forecast) stays band 9.
If N > 0.0 and SumAbsD > 0.0 Then
   Sbi = SumD * SquareRoot(2.0 * N / PI) / (SumAbsD * SBI_Function_TQuantile(Max(1, ToInteger(N) - 1)));
EndIf;
Band = SBI_Function_Band(Sbi, N, SumAbsD, CONST_Evidence, CONST_Tendency);

Result = [Sbi, N, SumD, SumAbsD, SumF, SumA, ToFloat(Band), ToFloat(WindowBuckets)];

Result
