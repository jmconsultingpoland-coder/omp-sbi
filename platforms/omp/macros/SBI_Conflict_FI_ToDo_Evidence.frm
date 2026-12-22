//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        20-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   To-do conflict "SBI - evidence of bias" at FORECAST ITEM level.
//!   All logic lives in SBI_Core; this wrapper only maps the core result to the
//!   ViolationValue contract.
//!   ViolationValue: |SBI| when |SBI| > evidence threshold (band +2/-2), else 0.
//!   The direction (over / under) is shown by SBI_Conflict_FI_ExtraLine.
//!
//!   ConflictDef: ConflictObjectClassId = ForecastItem, ConflictType = UserDefined.
//!
//!KEYWORDS:    SBI, Conflict, ForecastItem, ToDo, Evidence
//!
//!CHANGES:
//!   20-10-2026 - Created.
//!

Import SBI_Core;

Vector Float MyResult;

MyResult = SBI_Core([ForecastItem], 0);

// [7] = band: 2 over-evidence, -2 under-evidence
If MyResult[7] == 2.0 or MyResult[7] == -2.0 Then
   Return Abs(MyResult[1]);
EndIf;

0.0
