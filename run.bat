@echo off
echo installing...
pip install -r requirements.txt
echo.
echo running...
python timer_shutdown_app.py
pause