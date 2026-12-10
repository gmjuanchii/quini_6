---
name: ejecutar-local
description: Ejecuta QUINI_6 en local con la última versión del código de la carpeta para probarlo a mano (Django en http://127.0.0.1:8000 + trabajadores procesar_extracciones y procesar_cargas + Tailwind). Detiene antes toda instancia anterior y verifica que no queden duplicados ni código viejo. Usar cuando se pida "ejecutá/levantá/arrancá la aplicación en local", "quiero probarla manualmente", "reiniciá el servidor o los trabajadores", o para detenerla ("pará la aplicación").
---

# Ejecutar QUINI_6 en local

Todo lo hace `ejecutar.ps1`, de esta carpeta. No arranques ni detengas procesos a mano: el script es el
que garantiza que haya **una sola instancia de cada proceso y con el código actual**.

## Arrancar (o reiniciar)

Con la herramienta PowerShell y `timeout: 600000` (un `npm ci` puede tardar):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/ejecutar-local/ejecutar.ps1
```

Llamalo así, tal cual: **sin `| Select-String`, `| Out-String` ni capturar su salida en una
variable**. Los procesos que arranca heredan esa tubería y la llamada no termina nunca.

El script, en orden:
1. Detiene todo `manage.py runserver|procesar_extracciones|procesar_cargas`, el vigilante de Tailwind
   y lo que escuche en el puerto 8000 (con su árbol de procesos), y comprueba que no quede nada.
2. Muestra la rama, el último commit y los cambios sin commit que se van a ejecutar.
3. Quita las variables `QUINI6_*`, `NEXT_PUBLIC_QUINI6_*` y `E2E_*` heredadas (manda el `.env`; así
   no se usa por error `e2e.sqlite3`) y, si el `.env` pide PostgreSQL, levanta `docker compose up -d --wait db`.
4. `pip install -e ".[dev]"` / `npm ci` **solo si** cambiaron `pyproject.toml` / `package-lock.json`.
5. `npm run build:django` (CSS y `static/vendor`, que no se versionan), `migrate` y `check`.
6. Arranca runserver, los dos trabajadores y `css:watch`, ocultos y con registro en `.<proceso>.log` /
   `.<proceso>.err.log` en la raíz.
7. Verifica: una sola instancia de cada uno, todas creadas en esta ejecución, el puerto 8000 es de
   este runserver, `/` responde 200, el CSS servido es idéntico al del disco y la página pide
   `app.css` y `ui.js` con `?v=` (la versión que pone `quini6/estaticos.py` con `DEBUG`).

Si termina con **LISTO**, informá al usuario en una respuesta corta: la dirección, la rama, el commit
y cuántos cambios sin commit incluye. Si termina con **FALLÓ** o con una excepción, leé el
`.err.log` del proceso indicado, explicá la causa y no dejes procesos sueltos arrancados por otra vía.

## Después de cambiar código en la misma sesión

runserver recarga Python y plantillas solo, pero **los trabajadores no** y el CSS de una clase
nueva depende de `css:watch`. Antes de decirle al usuario que vuelva a probar, ejecutá de nuevo el
script (es idempotente).

Con F5 alcanza: en local, cada `.js` y `.css` se pide con `?v=<fecha de modificación>`, así que un
cambio cambia la dirección y el navegador no reusa la copia vieja. Si aun así algo se ve viejo y en
incógnito no, buscá un estático pedido sin `{% static %}` (no lleva la versión) antes de culpar a la
caché; Ctrl+F5 solo sirve para confirmarlo, no es la solución. Las fuentes no llevan versión a
propósito (deben coincidir con su `preload`).

## Detener

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/ejecutar-local/ejecutar.ps1 -Detener
```

## Notas

- Detener un trabajador a mitad de una extracción o carga es seguro: ambos reanudan lo interrumpido.
- Detiene cualquier `manage.py runserver` de la máquina (también de otra copia del repositorio): es
  intencional, para que el puerto 8000 sirva siempre esta carpeta.
- Solo cubre la interfaz de Django (`QUINI6_RUTAS_NEXT` vacía). Next.js y Caddy siguen
  `specs/003-modernizacion-ui-ux/quickstart.md` § 2.
