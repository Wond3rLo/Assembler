@echo off
set PYTHONPATH=src
if "%~1"=="asm" (
    shift
    python -m assembler %*
) else if "%~1"=="vm" (
    shift
    python -m interpreter %*
) else (
    python -m assembler %*
)
