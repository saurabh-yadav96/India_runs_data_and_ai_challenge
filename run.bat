@echo off
REM Redrob Hackathon — convenience runner
REM Usage: run.bat
REM Produces output\submission.csv from candidates.jsonl

echo Running Redrob Candidate Ranker...
python rank.py --candidates candidates.jsonl --out output\submission.csv
if %ERRORLEVEL% NEQ 0 (
    echo Ranking failed.
    exit /b %ERRORLEVEL%
)

echo.
echo Validating submission...
python validate_submission.py output\submission.csv
if %ERRORLEVEL% EQU 0 (
    echo All checks passed. Output: output\submission.csv
) else (
    echo Validation found issues.
)
