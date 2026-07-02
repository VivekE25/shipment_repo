@echo off
rem ------------------------------------------------------------
rem Updated run_upl.bat – launcher for Shipment Cost Calculator
rem ------------------------------------------------------------

rem Ensure we are in the correct directory (handles double‑click from elsewhere)
cd /d "A:\UPL Project\Shipment cost calculator"

rem ------------------------------------------------------------
rem Create a fresh virtual environment if it does not already exist
rem ------------------------------------------------------------
if not exist ".venv" (
    echo Creating virtual environment ...
    python -m venv .venv
) else (
    echo Virtual environment already exists.
)

rem ------------------------------------------------------------
rem Activate the virtual environment
rem ------------------------------------------------------------
call .venv\Scripts\activate.bat

rem ------------------------------------------------------------
rem Upgrade pip (optional but recommended)
rem ------------------------------------------------------------
python -m pip install --upgrade pip

rem ------------------------------------------------------------
rem Install / update project dependencies
rem ------------------------------------------------------------
python -m pip install -r requirements.txt

rem ------------------------------------------------------------
rem Launch Streamlit using the interpreter from the activated venv
rem ------------------------------------------------------------
python -m streamlit run app_streamlit.py

rem Keep the window open after Streamlit exits
pause
