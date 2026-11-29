# Guía de verificación (Quickstart): Extraer y cargar sorteos desde Administración

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md)

Escenarios que una persona sin conocimientos técnicos comprueba desde la aplicación (Const. VI). Las pruebas automáticas los complementan ([research.md](research.md) R-20).

## 1. Preparación

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver                 # http://127.0.0.1:8000/
python manage.py procesar_cargas           # otra terminal: trabajador de las cargas (R-07)
python manage.py procesar_extracciones     # otra terminal, solo para el escenario 3.3
npm run dev -w frontend; docker compose up -d proxy   # para repetir todo detrás de Caddy (§ 6)
```

Cuentas: `admin1@ejemplo.com` y `admin2@ejemplo.com` con permiso (`python manage.py otorgar_admin <correo>`) y `comun@ejemplo.com` sin permiso.

Archivos de muestra en `tests/fixtures/cargas/` (los arma la implementación; ver [contracts/carga.md](contracts/carga.md)):

| Archivo | Contenido |
|---------|-----------|
| `valido-3.0.csv` | 3 sorteos nuevos "Recuperado" (3420 a 3422) |
| `parcial-3.0.csv` | Sorteo 3423 "Recuperado parcialmente": Siempre Sale sin premios (`No disponible`); fila 12 con `47` en `numero_3` |
| `estados-3.0.csv` | Sorteo 3424 con cada estado: `No disponible`, `Sin determinar`, `Sin ganadores`, vacante, discrepancia de importes, dato sin corroborar, `Categoría de 5 aciertos`; y 3425 "No recuperado" |
| `encabezado-roto.csv` | Encabezado alterado |
| `valido-1.0.csv`, `valido-2.0.csv` | Un sorteo cada uno con la gramática de su versión (R-02) |
| `grande.csv` | Más de 5 MB |
| `anual-3.0.csv` | Archivo anual de ≈ 1,1 MB (o el descargado de una extracción real de un año) |

## 2. Navegación (HU-03)

| # | Pasos | Esperado | AC |
|---|-------|----------|----|
| 2.1 | Ingresar como `admin1` y hacer clic en "Administración" | Pantalla con "Administrar sorteos" y "Administrar permisos", de igual apariencia, cada una con su descripción | AC-3.1 |
| 2.2 | Elegir "Administrar sorteos" | Listado de sorteos; arriba, "Extraer sorteo" y "Cargar sorteo" del mismo tamaño, forma y color; no figura "Extracción histórica de sorteos" | AC-3.2 |
| 2.3 | Clic en "Extraer sorteo" | Pantalla de Extracción histórica de siempre | AC-3.3 |
| 2.4 | Volver y clic en "Cargar sorteo" | Pantalla de carga con la subida de archivos y "Cargar a mano" | AC-3.4, AC-1.12 |
| 2.5 | Mirar la parte superior de cada pantalla | "Administración › Administrar sorteos › Cargar sorteo"; cada nivel anterior es un enlace que funciona | AC-3.5 |
| 2.6 | Ingresar como `comun`; escribir `/administracion/`, `/administracion/cargas/` y `/administracion/permisos/` | No ve "Administración" en el menú; cada dirección muestra "Sin permisos para acceder a esta sección". Sin sesión, piden ingresar | AC-3.6 |
| 2.7 | Repetir 2.1 a 2.5 a 360 px, solo con el teclado y con el lector de pantalla | Todo visible sin desplazamiento horizontal; se recorre y se anuncia la ruta de navegación | AC-3.7 |

## 3. Cargar archivos (HU-01)

| # | Pasos | Esperado | AC |
|---|-------|----------|----|
| 3.1 | En "Cargar sorteo", elegir `valido-3.0.csv`, `parcial-3.0.csv` y `encabezado-roto.csv` | Con scripts, la pantalla lista los tres nombres antes de enviar | AC-1.1 |
| 3.2 | "Revisar archivos" | Por archivo: nombre, versión, filas, sorteos, cuántos se crean / reemplazan / sin cambios / no se cargan; errores por fila ("Fila 12: el valor 47 de numero_3 no es un número del 00 al 45") y advertencias. "Todavía no se guardó nada". En otra pestaña, el listado de sorteos y los resultados públicos no cambiaron | AC-1.2, AC-1.8 |
| 3.3 | "Cargar archivos" y esperar | Avance "N de 3 archivos procesados" y, al terminar, resumen: `valido-3.0.csv` "Cargado", `parcial-3.0.csv` "Cargado con advertencias", `encabezado-roto.csv` "No se pudo cargar — El encabezado no corresponde a ninguna versión del contrato" | AC-1.3, AC-1.4 |
| 3.4 | Abrir "Administrar sorteos" | 3420 a 3423 con su número, fecha y modalidades, en Borrador; como visitante, "Pendiente de validación" | AC-1.5 |
| 3.5 | Abrir el 3423 | Siempre Sale con sus categorías "no disponible" (nunca 0 ni vacante); el resto cargado | AC-1.6 |
| 3.6 | Cargar `estados-3.0.csv` | 3425 "No recuperado: no se carga"; 3424 con los bloques en conflicto "Observado" y "Categoría de 5 aciertos" advertida | AC-1.7, AC-2.5 |
| 3.7 | Volver a cargar `valido-3.0.csv` | Todos sus sorteos "Sin cambios"; el historial de 3420 no muestra versiones nuevas | AC-1.9, SC-004 |
| 3.8 | Tras confirmar, pulsar "Atrás" y reenviar, o hacer doble clic en "Cargar archivos" | Se muestra el resumen de la carga ya hecha; no se repite | AC-1.10 |
| 3.9 | Elegir `grande.csv`; después, 21 archivos | "El archivo grande.csv supera el tamaño máximo de 5 MB" / "El lote supera el máximo de 20 archivos o 50 MB"; nada se procesa | AC-1.11 |
| 3.10 | "Cargar a mano" | El formulario de carga manual de siempre | AC-1.12 |
| 3.11 | Repetir 3.1 a 3.3 con los scripts desactivados | Funciona; la página se recarga entre la revisión y el resumen | AC-1.13 |
| 3.12 | Cargar `valido-1.0.csv` y `valido-2.0.csv` | Ambos "Cargado"; los valores coinciden con el archivo | FR-008 |
| 3.13 | Revisar `anual-3.0.csv` y cronometrar | La revisión previa aparece en 30 segundos o menos | SC-008 |
| 3.14 | Comparar 20 sorteos al azar de `anual-3.0.csv` con lo que muestra la revisión del sorteo | 100 % de números, ganadores e importes coincide | SC-002 |

## 4. Revisar y publicar (HU-02, HU-05)

| # | Pasos | Esperado | AC |
|---|-------|----------|----|
| 4.1 | Publicar a mano el 3426 con un importe; cargar un archivo con el 3426 y otro importe | El público sigue viendo el importe anterior | AC-2.1, RN-11 |
| 4.2 | Abrir el bloque de premios del 3426 | Nombre del archivo, fecha y hora de la carga, fuente registrada, procedencia, discrepancias y observaciones; "Publicado vigente" y "Nuevo" lado a lado con "Cambia" en el importe | AC-2.2, AC-2.3 |
| 4.3 | Un archivo con un importe individual `No disponible` para el 3426 | La versión nueva muestra el valor publicado con "Conservado de la versión anterior" | AC-2.4 |
| 4.4 | Resolver una observación dejando "no disponible" un dato publicado e intentar publicar | Exige confirmar "Se pierde un dato publicado: <dato>" | AC-2.4 |
| 4.5 | Publicar la versión nueva del 3426 y consultar como visitante | Importe nuevo y "Corregido el dd/mm/aaaa"; las estadísticas, el gráfico y las jugadas del 3426 lo usan | AC-2.6, SC-006 |
| 4.6 | Revisar el 3420 (archivo totalmente válido) | Ningún bloque publicado automáticamente | AC-2.7 |
| 4.7 | Un dato con procedencia "Calculado" | "Calculado: importe individual × ganadores" para el administrador; el visitante, tras publicar, ve el valor sin marca | AC-5.3 |
| 4.8 | Historial del 3426 | "Cargar desde archivo" con fecha, administrador, archivo, versión del contrato, valor anterior y nuevo; la publicación muestra qué versión sustituyó a cuál y desde qué archivo | AC-5.1, AC-5.2 |
| 4.9 | Volver a "Cargar sorteo" | Lista de cargas con fecha y hora, administrador y resultado por archivo; abrir un resumen y descargar un archivo con su nombre original (también el que no se pudo cargar) | AC-5.4 |

## 5. Permisos (HU-04)

| # | Pasos | Esperado | AC |
|---|-------|----------|----|
| 5.1 | "Administrar permisos" como `admin1` | Lista con `admin1` ("Cuenta actual") y `admin2`; formulario para otorgar | AC-4.1 |
| 5.2 | Otorgar a `comun@ejemplo.com` | "Se otorgó el permiso de administrador a comun@ejemplo.com."; en la sesión de `comun`, "Administración" aparece al recargar | AC-4.2 |
| 5.3 | Otorgar a `nadie@ejemplo.com` y a `admin2` | "No existe una cuenta con ese correo." / "La cuenta ya tiene permiso de administrador." junto al campo | AC-4.3 |
| 5.4 | ⋮ "Quitar permiso" sobre `admin2` y confirmar | Página de confirmación con el correo; luego "Se quitó el permiso…"; `admin2`, con su sesión abierta, recibe "Sin permisos…" en su siguiente consulta | AC-4.4, FR-023 |
| 5.5 | Dejar un único administrador e intentar quitarse el permiso | "Debe quedar al menos un administrador…"; el permiso se conserva | AC-4.5 |
| 5.6 | Con otro administrador, quitarse el propio permiso | Llega al inicio con "Se quitó el permiso de administrador a su cuenta." y sin "Administración" | AC-4.6 |
| 5.7 | Mirar el historial | Cada cambio con fecha y hora, quién, a qué cuenta y la acción, del más reciente al más antiguo; los de consola dicen "consola" | AC-4.7 |
| 5.8 | `python manage.py quitar_admin <último administrador>` | Rechazo con el mismo motivo; `otorgar_admin` sigue funcionando | AC-4.8 |

## 6. Las dos interfaces

Con Caddy (`docker compose up -d proxy`) y `QUINI6_RUTAS_NEXT` con los patrones de [contracts/rutas.md](contracts/rutas.md) § 4, repetir §§ 2 a 5 en `http://localhost:8080/`: mismo contenido, textos y comportamiento; `X-Interfaz: next` en las pantallas nuevas y `django` en la descarga de archivos. Un lote de 50 MiB en total pasa por Caddy y por Next.js sin 413 (research R-13). Automatizado:

```powershell
pytest
ruff check .
npm run lint -w frontend; npm run typecheck -w frontend; npm run test -w frontend
npm run e2e                                   # guiones 004-hu01 … 004-hu05, Django y Next.js, con y sin scripts, axe, 360 px
```

---

## 7. Ampliación: preparación (HU-06 a HU-09)

Además de § 1: cargar cinco archivos anuales (o `python manage.py preparar_e2e`, que deja 120 sorteos de dos años) para tener **más de 500 sorteos**. Entre ellos, para § 9 y § 10, hacen falta:

- uno Observado;
- uno sin fuente registrada;
- uno cuya corrección deja sin valor un importe publicado;
- uno con dos modalidades con los mismos seis números;
- varios listos para publicar;
- uno publicado con 3 jugadas de `comun@ejemplo.com`;
- uno en Borrador sin jugadas.

El trabajador `procesar_cargas` debe estar corriendo (publicación en lote, research R-24).

## 8. Páginas y filtros (HU-06)

| # | Pasos | Resultado esperado | Ref. |
|---|-------|--------------------|------|
| 8.1 | Abrir "Administrar sorteos" | 50 sorteos, del más reciente al más antiguo; "Sorteos 1 a 50 de {total}"; "Anterior", "Siguiente" y números de página con la actual señalada | AC-6.1 |
| 8.2 | "Año" = 2024 → "Aplicar filtros" | Solo sorteos de 2024 y su total; "Año" ofrece solo años con sorteos | AC-6.2 |
| 8.3 | Ir a la página 2, abrir un sorteo, "Volver a sorteos"; después "Atrás" del navegador y recargar | Siempre la página 2 con el filtro 2024; la dirección incluye los filtros | AC-6.7 |
| 8.4 | "Número desde" 3200, "Número hasta" 3210; después los dos en 3205 | Del 3200 al 3210 inclusive; después solo el 3205 | AC-6.3 |
| 8.5 | Período con el calendario; después escribiendo `01/03/2024` | Sorteos del período, extremos incluidos; el campo muestra la fecha al volver | AC-6.4 |
| 8.6 | "Revisión" = "Con errores bloqueantes" junto con "Año" | Sorteos que cumplen los dos; el resumen "Filtros: año 2024 · revisión: con errores bloqueantes" | AC-6.5, AC-6.6 |
| 8.7 | "Número desde" 3300 y "Número hasta" 3200; después una fecha `31/02/2024` | El motivo junto al campo y el listado sin cambios | AC-6.8 |
| 8.8 | Filtros sin coincidencias → "Quitar filtros" | "Ningún sorteo coincide con los filtros." → listado completo | AC-6.9 |
| 8.9 | Escribir en la dirección `?pagina=999` | La última página | AC-6.10 |
| 8.10 | A 360 px, con teclado y lector de pantalla | "Filtros (n aplicados)" plegado, sin desplazamiento horizontal; el lector anuncia "Sorteos … de …" | AC-6.11 |

## 9. Columna "Revisión" (HU-07)

| # | Pasos | Resultado esperado | Ref. |
|---|-------|--------------------|------|
| 9.1 | Mirar la columna en los sorteos de § 7 | Observado y sin fuente: "Con errores bloqueantes: n bloques"; pérdida de dato: "Requiere publicación individual"; mismos números: "Con advertencias"; listos: "Listo para publicar"; publicado: "Sin pendientes"; cada uno con icono y texto | AC-7.1 a AC-7.4 |
| 9.2 | Abrir el sorteo "Con errores bloqueantes" | En cada bloque afectado, el mismo texto que impide publicarlo | AC-7.5 |
| 9.3 | Intentar publicar desde el sorteo un bloque contado como bloqueado y otro como listo | El bloqueado no se publica; el listo se publica sin pedir confirmar advertencias (solo el cotejo) | AC-7.6 |
| 9.4 | Resolver la observación y volver al listado | La revisión cambió en esa consulta | AC-7.7 |

## 10. Publicar los sorteos filtrados (HU-08)

| # | Pasos | Resultado esperado | Ref. |
|---|-------|--------------------|------|
| 10.1 | Filtrar 2024 → "Publicar sorteos filtrados" | Confirmación sin publicar nada: filtros, sorteos y bloques (con cuántas correcciones), "Quedan fuera" agrupado por sorteo con su motivo (bloqueante, Observado, "Perdería un dato publicado…"), advertencias listadas | AC-8.1, AC-8.2 |
| 10.2 | Como visitante, en otra ventana | Nada cambió todavía | AC-8.2 |
| 10.3 | "Publicar n bloques" sin marcar el cotejo | Motivo junto a la casilla; nada publicado | AC-8.4 |
| 10.4 | Marcar el cotejo pero no las advertencias | La ayuda "Sin confirmar las advertencias se publican n bloques" y, al publicar, los bloques con advertencias quedan fuera ("Advertencias sin confirmar") | AC-8.3 |
| 10.5 | Repetir con las dos casillas; mientras avanza, ir al listado y volver | Aviso "Hay una publicación … en curso" con el avance y el enlace; al terminar, el resumen: publicados y fuera con su motivo | AC-8.5, AC-8.10 |
| 10.6 | Botón "Atrás" y reenviar la confirmación | No se publica dos veces; se ve el mismo resumen | AC-8.9 |
| 10.7 | Como visitante | Los sorteos publicados se ven en resultados, premios y estadísticas; las correcciones dicen "Corregido el dd/mm/aaaa"; los Observados siguen "Pendiente de validación"; Premio Extra solo si sus tres extracciones están publicadas | AC-8.6 |
| 10.8 | Preparar un lote; en otra pestaña, editar uno de sus bloques; confirmar | Ese bloque queda fuera: "Cambió después de la confirmación" | AC-8.7 |
| 10.9 | Quitar todos los filtros → "Publicar sorteos filtrados" | El aviso destacado "No hay filtros aplicados: se publican los bloques listos de todos los sorteos (n)." | AC-8.1, RN-23 g |
| 10.10 | Filtrar por "Revisión: con errores bloqueantes" → "Publicar sorteos filtrados" | "Ningún bloque de los sorteos filtrados se puede publicar." sin botón | AC-8.8 |
| 10.11 | Historial de un sorteo publicado en lote | "Publicación de sorteos filtrados", con fecha, hora y administrador | AC-8.11 |
| 10.12 | Repetir 10.1 a 10.5 sin scripts | Funciona recargando la página para ver el avance | AC-8.12 |

## 11. Eliminar un sorteo (HU-09)

| # | Pasos | Resultado esperado | Ref. |
|---|-------|--------------------|------|
| 11.1 | ⋮ del sorteo en Borrador sin jugadas → "Eliminar sorteo" | Confirmación con número, fecha, estado, revisión, "Se elimina…", "No tiene jugadas de usuarios", "Esta acción no se puede deshacer."; sin campo de número | AC-9.1, AC-9.2 |
| 11.2 | Confirmar | Vuelve al listado con los mismos filtros y "Se eliminó el sorteo N.º n."; el sorteo no figura | AC-9.4 |
| 11.3 | ⋮ del sorteo publicado con 3 jugadas → "Eliminar sorteo" | "Este sorteo está publicado: desaparecerá…", "Se eliminan 3 jugadas de usuarios" (sin ningún dato de la cuenta) y el campo del número | AC-9.2, AC-9.3 |
| 11.4 | Escribir otro número y confirmar; después el correcto | "El número no coincide con el del sorteo." y nada eliminado; después, eliminado | AC-9.3 |
| 11.5 | Como visitante y como `comun@ejemplo.com` | El sorteo no está en resultados, premios, estadísticas ni gráfico; las 3 jugadas ya no están en "Mis jugadas"; la dirección del sorteo responde como inexistente | AC-9.5 |
| 11.6 | Buscar el sorteo en el listado, los filtros y el historial; abrir la carga de la que vino | No hay rastro; la carga conserva su resumen y su archivo | AC-9.6 |
| 11.7 | Iniciar una publicación en lote que incluya un sorteo e intentar eliminarlo mientras avanza | "El sorteo se está usando en una carga o en una publicación en curso. Inténtelo cuando termine." | AC-9.7 |
| 11.8 | Volver a cargar el archivo del sorteo eliminado | Se crea como sorteo nuevo, sin versiones ni historial anteriores | AC-9.8 |

## 12. Ampliación en las dos interfaces

Repetir §§ 8 a 11 detrás de Caddy (como § 6): las rutas nuevas siguen a la pantalla 6 (`X-Interfaz: next` cuando está conmutada). Automatizado: `npm run e2e` con los guiones `004-hu06-filtros`, `004-hu07-revision`, `004-hu08-publicar-lote` y `004-hu09-eliminar`, y la prueba de rendimiento de NFR-009 en `pytest` (research R-22).
