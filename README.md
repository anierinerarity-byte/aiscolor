# Catálogo web AIS Color (Django)

Catálogo de diseños de sublimación con la identidad de AIS: fondo azul marino `#0F172A`, logo y acentos en naranja `#FF3503`, tipografía Akzidenz-Grotesk (Regular + Condensed).

**Lo que hace**
- Público: ver diseños, buscar, filtrar por categoría, abrir el detalle, **seleccionar** los que quiera ("Mi selección") y enviar la lista por WhatsApp o copiarla.
- Administrador: **subida múltiple** (muchas fotos a la vez, con título y descripción de cada una) en `/panel/subir/`, y gestión completa (editar, ocultar, borrar, categorías) en `/admin/`.

---

## 1. Requisitos

- Python **3.10 o superior**.
- Windows 10/11, o Linux (Ubuntu, Debian, Mint, Fedora…).
- La primera vez hace falta internet para instalar las librerías. Después funciona sin internet, solo con la red local.

**Instalar Python**
- Windows: descarga desde python.org y marca **"Add python.exe to PATH"** en el instalador.
- Linux (Debian/Ubuntu): `sudo apt update && sudo apt install -y python3 python3-venv python3-pip`
- Linux (Fedora): `sudo dnf install -y python3 python3-pip`

## 2. Primer arranque (rápido)

Descomprime la carpeta `ais_catalogo` donde quieras (por ejemplo `C:\ais_catalogo` o `~/ais_catalogo`).

**Windows:** doble clic en `iniciar_windows.bat`.

**Linux:** abre una terminal en la carpeta y ejecuta:
```bash
./iniciar_linux.sh
```
(Si no deja, primero `chmod +x iniciar_linux.sh`.)

El script crea el entorno virtual, instala todo, prepara la base de datos y arranca el servidor en el puerto **8000**. Al final muestra las direcciones para entrar.

## 3. Crear el usuario administrador (solo una vez)

Con el servidor detenido (o en otra ventana), en la carpeta del proyecto:

**Windows (CMD):**
```bat
venv\Scripts\activate
python manage.py createsuperuser
```
**Linux:**
```bash
source venv/bin/activate
python manage.py createsuperuser
```
Pon usuario, correo (puede ir vacío) y contraseña. Luego entra en `http://localhost:8000/admin/` con ese usuario. Al iniciar sesión verás en el menú del catálogo los accesos **Subir** y **Panel**.

## 4. Subir diseños (vista de administrador)

1. Inicia sesión en `/admin/`.
2. Ve a `/panel/subir/` (o el botón **Subir** del menú; también hay "Subida múltiple" dentro de *Diseños* en el panel).
3. Toca el recuadro y elige muchas imágenes a la vez (o arrástralas). Puedes volver a tocar para agregar más.
4. Para cada imagen aparece una fila con su vista previa, **título** y **descripción**. Si dejas el título vacío se usa el nombre del archivo.
5. Elige una categoría (o crea una nueva) y pulsa **Subir**. Verás una barra de progreso.

Para editar, ocultar o borrar diseños: `/admin/` → Diseños (puedes marcar "Visible" y "Destacado" directamente en la lista).

## 5. Poner el catálogo en la red local (la laptop como servidor)

Idea: el programa escucha en `0.0.0.0:8000`, o sea, **en todas las tarjetas de red** de la laptop. Los demás dispositivos conectados al mismo Wi-Fi entran con la IP de la laptop.

### 5.1 Averiguar la IP de la laptop

**Windows:** abre CMD y ejecuta `ipconfig`. Busca **"Dirección IPv4"** del adaptador Wi-Fi (ej. `192.168.1.35`).

**Linux:** `hostname -I` (o `ip a`). Usa la que empieza por `192.168.` o `10.`.

Los clientes entrarán a: **`http://192.168.1.35:8000`** (con tu IP real).

### 5.2 Abrir el puerto en el firewall

**Windows** (CMD o PowerShell **como administrador**):
```bat
netsh advfirewall firewall add rule name="Catalogo AIS" dir=in action=allow protocol=TCP localport=8000
```
Además, en *Configuración → Red e Internet → Wi-Fi → tu red*, el perfil debe estar en **Privada** (si está en Pública, Windows bloquea las conexiones entrantes). Si Windows muestra un aviso de firewall al arrancar, pulsa **Permitir acceso** en red privada.

**Linux con UFW (Ubuntu/Mint/Debian):**
```bash
sudo ufw allow 8000/tcp
sudo ufw status
```
**Linux con firewalld (Fedora/CentOS):**
```bash
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```
Si no usas firewall, no hace falta nada.

### 5.3 Probar desde otro dispositivo

Con el servidor corriendo, desde un celular **conectado al mismo Wi-Fi** abre `http://IP-DE-LA-LAPTOP:8000`. Debe verse el catálogo.

**Si no abre, revisa en este orden:**
1. ¿Ambos dispositivos están en la **misma red** Wi-Fi?
2. ¿El servidor sigue corriendo (ventana abierta)?
3. ¿Abriste el puerto en el firewall (5.2)? En Windows, ¿la red es Privada?
4. Algunos routers tienen **"aislamiento de clientes / AP isolation"**: impide que los dispositivos se vean entre sí. Desactívalo en el router.
5. Escribe `http://` (no `https://`) y no olvides `:8000`.

### 5.4 Sin router: usar la laptop como punto de acceso

- **Windows 10/11:** *Configuración → Red e Internet → Zona con cobertura inalámbrica móvil* → activar. Los celulares se conectan a ese Wi-Fi y entran a `http://192.168.137.1:8000` (esa IP suele ser fija en Windows).
- **Linux:** *Configuración → Wi-Fi → Activar punto de acceso* (NetworkManager). La IP de la laptop suele ser `10.42.0.1` → `http://10.42.0.1:8000`.

### 5.5 Que la IP no cambie

El router puede cambiar la IP de la laptop al reiniciar. Dos soluciones:
- **Recomendada:** en el router, reserva una IP para la laptop (*DHCP reservation / IP estática por MAC*).
- O fija la IP en la propia laptop (Configuración de red → IPv4 manual).

Consejo: imprime un **código QR** con la dirección `http://TU-IP:8000` (cualquier generador de QR) y ponlo en la tienda para que los clientes lo escaneen.

### 5.6 Usar el puerto 80 (sin escribir `:8000`)

Opcional. Cambia el puerto a 80:
- Windows: edita `iniciar_windows.bat` y cambia `8000` por `80` en la línea `waitress-serve` y abre el puerto 80 en el firewall. Ejecuta el `.bat` como administrador si algún programa ya usa el 80.
- Linux: los puertos bajo 1024 requieren privilegios. Lo más simple es redirigir:
  `sudo iptables -t nat -A PREROUTING -p tcp --dport 80 -j REDIRECT --to-port 8000`
  (o usar `sudo setcap 'cap_net_bind_service=+ep' $(readlink -f venv/bin/python3)` y `AIS_PUERTO=80`).

## 6. Que arranque solo al encender la laptop

**Windows (Programador de tareas):**
1. Abre *Programador de tareas → Crear tarea básica*.
2. Desencadenador: **Al iniciar el equipo** (o al iniciar sesión).
3. Acción: *Iniciar un programa* → elige `iniciar_windows.bat`; en "Iniciar en" pon la carpeta del proyecto.
4. En propiedades, marca "Ejecutar con los privilegios más altos".

**Linux (systemd).** Crea `/etc/systemd/system/ais-catalogo.service` (cambia `TU_USUARIO` y la ruta):
```ini
[Unit]
Description=Catalogo AIS
After=network-online.target
Wants=network-online.target

[Service]
User=TU_USUARIO
WorkingDirectory=/home/TU_USUARIO/ais_catalogo
ExecStart=/home/TU_USUARIO/ais_catalogo/venv/bin/waitress-serve --listen=0.0.0.0:8000 ais_catalogo.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```
Actívalo (después de haber corrido `iniciar_linux.sh` al menos una vez):
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ais-catalogo
sudo systemctl status ais-catalogo
```
Ver errores: `journalctl -u ais-catalogo -f`.

En ambos casos, configura la laptop para que **no se suspenda** al cerrar la tapa o por inactividad, o el catálogo se caerá.

## 7. Configuración del negocio (WhatsApp, nombre)

Se cambia con variables de entorno, o editando `ais_catalogo/settings.py`:

| Variable | Qué hace | Ejemplo |
|---|---|---|
| `AIS_WHATSAPP` | Número que recibe la selección (código de país, sin `+`) | `5355555555` |
| `AIS_NEGOCIO` | Nombre mostrado | `AIS Color` |
| `AIS_SECRET_KEY` | Clave secreta de Django (cámbiala) | una cadena larga aleatoria |

Windows (antes de arrancar, en la misma ventana): `set AIS_WHATSAPP=5355555555`
Linux: `export AIS_WHATSAPP=5355555555` (o `AIS_WHATSAPP=... ./iniciar_linux.sh`).
Con systemd agrega `Environment=AIS_WHATSAPP=5355555555` en `[Service]`.

## 8. Copias de seguridad y actualización

Todo lo importante está en **dos sitios** de la carpeta del proyecto:
- `db.sqlite3` (diseños, categorías, usuarios)
- `media/` (las imágenes)

Copia ambos a una memoria USB periódicamente. Para mover el catálogo a otra PC: instala Python, copia la carpeta completa (con esos dos elementos, sin `venv`) y ejecuta el script de inicio.

## 9. Tipografía y logo

- **Fuente:** Akzidenz-Grotesk es de pago. Si tienes la licencia, pon los `.woff2` en `catalogo/static/catalogo/fonts/` (ver `LEEME.txt` ahí). Sin ellos se usa Helvetica/Arial/Arial Narrow.
- **Logo:** `catalogo/static/catalogo/img/logo-ais.svg` es una redibujada aproximada del logotipo del manual. Para fidelidad exacta, reemplaza ese SVG y el contenido de `catalogo/templates/catalogo/_logo.html` por el vector original. El favicon es `favicon.svg` (la "S").

## 10. Seguridad (importante)

Está pensado para una **red local de confianza**. No lo expongas a Internet tal cual. Usa una contraseña de administrador fuerte, no compartas el Wi-Fi con desconocidos y haz copias de seguridad.

## Estructura

```
ais_catalogo/
├─ iniciar_windows.bat     iniciar_linux.sh
├─ manage.py   requirements.txt
├─ ais_catalogo/           (configuración Django)
└─ catalogo/               (app: modelos, vistas, plantillas, estáticos)
```
