@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist venv (
  echo Creando entorno virtual...
  py -3 -m venv venv || python -m venv venv
)
call venv\Scripts\activate.bat
pip install -q -r requirements.txt
python manage.py makemigrations catalogo --noinput
python manage.py migrate --noinput
python manage.py collectstatic --noinput >nul
echo.
echo ===============================================
echo  Catalogo AIS en marcha. Puerto: 8000
echo  En esta PC:  http://localhost:8000
echo  En la red:   http://TU-IP:8000   (mira IPv4 abajo)
echo ===============================================
ipconfig | findstr /i "IPv4"
echo.
echo Para detener: cierra esta ventana o pulsa Ctrl+C
waitress-serve --listen=0.0.0.0:8000 ais_catalogo.wsgi:application
pause
