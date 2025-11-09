@echo off
title gem5 DRAM Tester
color 0A
echo.
echo ======================================
echo    Starting gem5 DRAM Tester...
echo ======================================
echo.
echo Opening browser at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

wsl bash -c "cd ~/DRAM_Latency_Tester && source venv/bin/activate && streamlit run app.py"

pause
