//!
//!AUTHOR:      omp-sbi
//!
//!DATE:        21-10-2026
//!
//!PROJECT:     Systematic Bias Indicator (SBI) for OMP
//!
//!EXPLANATION:
//!   Maps an SBI value to its band (split out of SBI_Core to keep its
//!   cyclomatic complexity below the static code analysis threshold).
//!   [Input]
//!      ArgSbi, ArgN, ArgSumAbsD - SBI value and its components
//!      ArgEvidence, ArgTendency - thresholds (SBI_Core settings)
//!   [Output] Integer - 2 over-evidence, 1 over-tendency, 0 no bias,
//!            -1 under-tendency, -2 under-evidence, 9 no data (N = 0 or Sum|D| = 0)
//!
//!KEYWORDS:    SBI, Function, Band
//!
//!CHANGES:
//!   21-10-2026 - Created.
//!

Argument Float ArgSbi;
Argument Float ArgN;
Argument Float ArgSumAbsD;
Argument Float ArgEvidence;
Argument Float ArgTendency;

If ArgN <= 0.0 or ArgSumAbsD <= 0.0 Then
   Return 9;
EndIf;

If ArgSbi > ArgEvidence Then
   Return 2;
EndIf;

If ArgSbi < -ArgEvidence Then
   Return -2;
EndIf;

If ArgSbi > ArgTendency Then
   Return 1;
EndIf;

If ArgSbi < -ArgTendency Then
   Return -1;
EndIf;

0
