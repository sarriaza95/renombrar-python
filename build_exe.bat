@echo off
REM build_gui.bat - Crea un ejecutable de Windows con GUI para renombrar pólizas

REM 1) Crear entorno virtual
python -m venv .venv
call .venv\Scripts\activate

REM 2) Instalar dependencias
pip install --upgrade pip
pip install -r requirements.txt

REM 3) Construir ejecutable (1 solo archivo)
pyinstaller --onefile --name RenombrarPolizasGUI rename_policies.py

echo.
echo Listo. El ejecutable esta en: dist\RenombrarPolizasGUI.exe
pause
