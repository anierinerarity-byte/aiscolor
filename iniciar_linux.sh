#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
if [ ! -d venv ]; then
  echo "Creando entorno virtual..."
  python3 -m venv venv || { echo "Instala python3-venv (sudo apt install python3-venv)"; exit 1; }
fi
source venv/bin/activate
pip install -q -r requirements.txt
python manage.py makemigrations catalogo --noinput
python manage.py migrate --noinput
python manage.py collectstatic --noinput >/dev/null
PUERTO="${AIS_PUERTO:-8000}"
echo
echo "==============================================="
echo " Catálogo AIS en marcha. Puerto: $PUERTO"
echo " En esta PC:  http://localhost:$PUERTO"
for ip in $(hostname -I 2>/dev/null); do echo " En la red:   http://$ip:$PUERTO"; done
echo "==============================================="
exec waitress-serve --listen=0.0.0.0:$PUERTO ais_catalogo.wsgi:application
