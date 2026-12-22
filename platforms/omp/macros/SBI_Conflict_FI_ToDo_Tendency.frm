//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   To-do conflict "SBI - tendency to bias" at FORECAST ITEM level.
//!   ViolationValue: |SBI| when tendency < |SBI| <= evidence (band +1/-1), else 0.
//!   All logic lives in SBI_Core.
//!
//!   ConflictDef: ConflictObjectClassId = ForecastItem, ConflictType = UserDefined.
//!
//!KEYWORDS:    SBI, Conflict, ForecastItem, ToDo, Tendency
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Import SBI_Core;

Vector Float MyResult;

MyResult = SBI_Core([ForecastItem], 0);

// [7] = band: 1 over-tendency, -1 under-tendency
If MyResult[7] == 1.0 or MyResult[7] == -1.0 Then
   Return Abs(MyResult[1]);
EndIf;

0.0
