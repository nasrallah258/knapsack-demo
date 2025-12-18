@echo off
REM Windows Batch Script to Run Complete Knapsack Benchmark
REM Double-click this file to start!

echo ========================================
echo 0/1 Knapsack Benchmarking System
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from python.org
    echo.
    pause
    exit /b 1
)

echo Python detected!
echo.
echo This will run the complete 5-stage benchmark.
echo Estimated time: 2-5 minutes
echo.
pause

echo.
echo Running benchmark...
echo.

python run_full_benchmark.py

echo.
echo ========================================
echo Done! Check benchmark_results folder.
echo ========================================
echo.
pause
