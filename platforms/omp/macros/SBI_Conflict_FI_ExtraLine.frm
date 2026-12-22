//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   Extra line of the SBI To-do conflicts (Report tab > Extra line), e.g.
//!      "Over-forecast | SBI 1.42 | Bias 18.3% | 12 obs. in 12 buckets"
//!   Re-reads SBI_Core so the text always matches the conflict.
//!   Identifiers: ForecastItem (conflict object).
//!
//!KEYWORDS:    SBI, Conflict, ForecastItem, ToDo, ExtraLine
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!   21-10-2026 - Numbers formatted with Format(); explicit text when the lag forecast is empty.
//!

Import SBI_Core;

Vector Float MyResult;
String       Direction;
String       BiasText = "-";

MyResult = SBI_Core([ForecastItem], 0);

If MyResult[7] == 9.0 Then
   Return "SBI: no observations in the window";
EndIf;

If MyResult[1] > 0.0 Then
   Direction = "Over-forecast";
Else
   Direction = "Under-forecast";
EndIf;

// [3] Sum D / [5] Sum forecast = classic DP bias. Sum forecast 0 means the
// lag forecast line returned nothing in the window - shown explicitly.
If MyResult[5] != 0.0 Then
   BiasText = Format(100.0 * MyResult[3] / MyResult[5], "%.1f") + "%";
Else
   BiasText = "n/a (no lag forecast in window)";
EndIf;

Direction + " | SBI " + Format(MyResult[1], "%.2f") + " | Bias " + BiasText + " | " + ToString(ToInteger(MyResult[2])) + " obs. in " + ToString(ToInteger(MyResult[8])) + " buckets"
