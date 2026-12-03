# Quickstart: validación de "Sistema de diseño y patrones de pantalla"

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) | **Patrones**: [contracts/patrones.md](../../ui/patrones.md) (después de aprobado, `ui/patrones.md`)

Guía para comprobar cada historia **en las dos interfaces** (Django y Next.js detrás de Caddy), con y sin scripts, en tema claro y oscuro, a 360 y a 1280 px (y a 768 px cuando se indica). No incluye código: los detalles están en los contratos y en `tasks.md`.

## 1. Requisitos previos

- Los de [003 quickstart](../003-modernizacion-ui-ux/quickstart.md) § 1 (Python 3.12, Node 24, Docker Desktop, NVDA).
- Rama `005-sistema-diseno-patrones`.
- Para HU-05, HU-10 y HU-11, datos de prueba con **105 sorteos con todos sus bloques publicados** (más de 50 en administración) y, aparte, **exactamente 3 sorteos "Listos para publicar" y 2 "Con errores bloqueantes"** (el `preparar_e2e` actualizado en esta feature los crea; las contraseñas las imprime el comando). Para NFR-007, `python manage.py preparar_e2e --sorteos 1000`.

## 2. Puesta en marcha

Igual que [003 quickstart](../003-modernizacion-ui-ux/quickstart.md) § 2 (Django, trabajadores, Tailwind, Next.js y Caddy). Para ver **las dos interfaces con los mismos datos**:

```powershell
$env:QUINI6_E2E = "1"; python manage.py preparar_e2e
# Django directo: http://127.0.0.1:8000/   (todas las pantallas por Django)
# Detrás de Caddy con todas las rutas en Next.js (lista completa en 003 quickstart § 3):
$env:QUINI6_RUTAS_NEXT = $rutas; docker compose up -d proxy
npm run build -w frontend; npm run start -w frontend      # compilación de producción (R-19)
# http://localhost:8080/   — la cabecera X-Interfaz dice quién respondió
```

**Sin scripts**: en el navegador, desactivar JavaScript para el sitio (o el proyecto `sin-scripts` de Playwright). **Tema**: selector "Tema" del pie (Claro, Oscuro, Según el dispositivo).

## 3. Pruebas automáticas (al cerrar cada etapa)

```powershell
pytest                                   # dominio, vistas, API, catálogo, plurales, estructura
ruff check .
npm run test -w ui                       # contraste de los tokens y theme-color (SC-008)
npm run e2e                              # guiones + axe (wcag2a/aa, wcag21a/aa, wcag22aa) contra Django
$env:E2E_BASE_URL = "http://localhost:8080"; $env:E2E_RUTAS_NEXT = $rutas; $env:E2E_CONVIVENCIA = "1"; npm run e2e   # contra Next.js
npm run lint -w frontend; npm run typecheck -w frontend; npm run test -w frontend
npm run storybook:build -w frontend      # galería de componentes (AC-2.2)
npm run lhci -- --base http://localhost:8080 --ingreso http://127.0.0.1:8001   # presupuesto de JS (SC-009)
npm run capturas -w e2e                  # 360/768/1280 × claro/oscuro × Django/Next.js, para comparar con las de antes
```

Resultado esperado: todo en verde; axe sin incidencias críticas ni graves; ninguna pantalla por encima del presupuesto de JavaScript de [003] R-24 (cualquier aumento respecto de la medición previa se anota con su motivo); auditoría `web-design-guidelines` de los archivos cambiados sin hallazgos abiertos.

## 4. Escenarios manuales por historia

Cada fila se repite en las dos interfaces. "Medir" no exige leer código:

- **Contraste**: un verificador de contraste (por ejemplo, el selector de color de las herramientas del navegador, que muestra la relación junto al color, o el WebAIM Contrast Checker con los dos colores tomados con el cuentagotas).
- **Alto de una página**: el archivo `medidas.json` que deja `npm run capturas -w e2e`, o la captura de página completa del navegador, cuyo alto en píxeles muestra cualquier visor de imágenes.
- **Tamaño de un control o de un texto**: la regla o el inspector del navegador, o el guion E2E citado.

### HU-01 — Correcciones

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 1.1 | Administración › un sorteo › Premios de una modalidad, a 1280 px; luego a 360 px | Cada categoría en una fila con sus cuatro campos bajo "Ganadores", "Importe destinado", "Importe individual", "Pozo vacante"; a 360 px cada campo con su rótulo visible | AC-1.1, SC-001 |
| 1.2 | Con sesión de administrador, ancho 768, 820, 880, 1024 y 1280 px; mirar navegación y "Administrar sorteos" | Ninguna palabra partida; entre 768 y 1023 px se ve "Menú"; un correo largo pasa de línea sin desplazamiento | AC-1.2, SC-002 |
| 1.3 | Eliminar el sorteo 3319 (sin confirmar) | Ruta "Administración › Administrar sorteos › Eliminar sorteo N.º 3319" | AC-1.3 |
| 1.4 | Detalle de una jugada con 1 acierto; eliminar un sorteo con 1 jugada; Estadísticas con un período con 1 sorteo sin información | "1 acierto", "1 acierto — Sin premio", "Se elimina 1 jugada de usuarios", "… incluye 1 sorteo sin información" | AC-1.4 |
| 1.5 | Abrir `/resultados/1/` sin sesión | "Página inexistente" con título y enlace al inicio (nunca en blanco) | AC-1.5 |
| 1.6 | Panel de un sorteo con un bloque publicado y corrección en preparación | Indicación "corrección en preparación" en el encabezado del bloque | AC-1.6 |
| 1.7 | Sin scripts: "Registrar jugada" y un formulario con fecha | Un solo control de calendario por campo; la misma forma de elegir números que en Django | AC-1.7 |
| 1.8 | 360 px: atajos de período en Estadísticas; enlaces alternativos de Ingresar y Crear cuenta | Cada uno ≥ 44 px de alto | AC-1.8, SC-006 |
| 1.9 | Control por voz (o inspeccionar el nombre accesible del logotipo) | El nombre del enlace es "QUINI_6" | AC-1.9 |
| 1.10 | Resultados, Mis jugadas, detalle de extracción a 1280 px | Números de sorteo y fechas a la izquierda bajo su encabezado; importes, cantidades y porcentajes a la derecha con su encabezado también a la derecha | AC-1.10 |
| 1.11 | "Registrar jugada" a 360 px | "Número" y "Agregar" separados de la grilla con el mismo espacio que el resto del formulario | AC-1.11 |

### HU-02 — Patrones y componentes

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 2.1 | Leer [contracts/patrones.md](../../ui/patrones.md) | Cinco patrones, tres composiciones propias y RN-01 a RN-12 con ejemplo y esquema a 360/1280; el responsable lo aprueba (registrar fecha) antes de HU-03 | AC-2.1, FR-009 |
| 2.2 | Recorrer Storybook (`frontend/storybook-static/index.html`) en claro y oscuro | Encabezado de página, barra de resultados, filtro aplicado, lista de datos, filtros, insignia, confirmación, paginación, estado vacío, tabla y los componentes de [004], con todos sus estados | AC-2.2, UX-SIS-02 |
| 2.3 | Comparar un componente en las dos interfaces con NVDA | Mismo aspecto, texto y anuncio | AC-2.3 |
| 2.4 | Historial vacío de un sorteo en una ventana alta | El pie al final de la ventana, sin franja debajo | AC-2.4 |
| 2.5 | Tarjeta de "Últimos resultados" | Espacio superior = inferior | AC-2.5 |
| 2.6 | "Sorteo N.º 3320 — sorteo del 02/12/2026" a 360 px | Sin una palabra sola en la última línea | AC-2.6 |
| 2.7 | Teléfono en tema oscuro (o emulación) | La barra del navegador toma el fondo oscuro; al cambiar el tema del dispositivo con la página abierta, también cambia | AC-2.7 |
| 2.8 | Interfaz nueva con la red limitada ("Slow 4G" en las herramientas del navegador): desde Administración, seguir el enlace a Administrar sorteos; después recargar, y repetir sin scripts | Al seguir el enlace, mientras llegan los datos, "Cargando…" con su icono en el área de contenido; NVDA lo anuncia; con "reducir movimiento", el icono no gira. Al recargar y sin scripts, la página llega completa, sin marcador | AC-2.8, FR-029 |

### HU-03 — Confirmaciones

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 3.1 | Abrir las cinco confirmaciones (eliminar extracción, quitar permiso, eliminar sorteo, publicar bloque, eliminar jugada), sin scripts | Mismo orden: ruta (admin) y "Volver"; título-pregunta con la entidad; datos; aviso; campo si corresponde; "Cancelar" a la izquierda con el foco, acción a la derecha | AC-3.1, AC-3.2, SC-004 |
| 3.2 | Mirar las acciones | Eliminar/quitar: destructivo con icono; publicar: principal | AC-3.3 |
| 3.3 | A 360 px | Acción a todo el ancho arriba, "Cancelar" debajo | AC-3.4 |
| 3.4 | Con scripts: eliminar extracción y quitar permiso desde el ⋮ | Diálogo con la misma composición; Escape y "Cancelar" cierran sin efecto | AC-3.5 |

### HU-04 — Formularios

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 4.1 | Números de una modalidad a 1280 y 360 px | Seis campos en una fila de columnas iguales; a 360 px dos filas de tres; rótulos de una línea | AC-4.1 |
| 4.2 | Panel: "Marcar como Observado" sin motivo | Botón secundario ≥ 44 px; el error con icono junto al motivo | AC-4.2 |
| 4.3 | Cargar sorteo, sin scripts | Área delimitada con botón secundario ≥ 44 px para elegir archivos | AC-4.3 |
| 4.4 | Cualquier formulario a 1280 y 360 px | Acciones al pie; principal a la derecha y "Cancelar" a su izquierda; a 360 px principal a todo el ancho y "Cancelar" debajo | AC-4.4 |
| 4.5 | Grilla 00–45: tomar con el verificador de contraste el color del borde de una casilla no elegida y el de su fondo | Relación ≥ 3:1, igual que el borde de los demás campos | AC-4.5 |
| 4.6 | Ayudas de importe | "por ejemplo, 1.500,50" en todas | AC-4.6 |
| 4.7 | Premios: cambiar un importe y (a) recargar, (b) en la interfaz nueva, pulsar "Resultados" en la navegación, (c) pulsar "Cancelar", (d) guardar; repetir sin scripts | (a) y (b) piden confirmar; (c) y (d) no; sin scripts, ningún aviso. Igual en Registrar jugada | AC-4.7 |

### HU-05 — Listados con filtros

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 5.1 | "Administrar sorteos" | "Extraer sorteo" y "Cargar sorteo" secundarios e iguales en el encabezado; ningún botón principal | AC-5.1 |
| 5.2 | Filtros | Grupos "Sorteo", "Fecha del sorteo", "Situación"; rangos en la misma fila desde 768 px; "Aplicar filtros" secundario al pie | AC-5.2 |
| 5.3 | Filtrar año 2026 + revisión "Listo para publicar"; quitar solo el año | Total + dos filtros aplicados + "Quitar filtros"; al quitar el año queda la revisión y la dirección cambia | AC-5.3 |
| 5.4 | Con filtros: la acción masiva | "Publicar los 12 sorteos filtrados" junto al total; sin filtros, el aviso de [004] AC-8.1 | AC-5.4 |
| 5.5 | Columna "Modalidad" | Una línea: "7 de 9 bloques publicados · 2 sin cargar"; en gris si solo quedan sin cargar; plural correcto | AC-5.5 |
| 5.6 | Una fila | El número es el enlace; el ⋮ no repite "Ver sorteo" | AC-5.6 |
| 5.7 | Extracción histórica: elegir un estado | Nada cambia hasta "Aplicar filtros"; misma composición | AC-5.7 |
| 5.8 | Listados con más de una página | Números, "Anterior", "Siguiente", "Página N de M", actual señalada | AC-5.8 |
| 5.9 | A 360 px | "Filtros (n)" plegado; "Aplicar filtros" a todo el ancho; tarjetas compactas | AC-5.9 |
| 5.10 | 50 sorteos por página: alto de la página en `medidas.json` o en la captura de página completa, a 1280 y a 360 px | ≤ 4.000 px a 1280 y ≤ 12.000 px a 360 (también lo comprueba `005-hu05-listados.spec.ts`) | AC-5.10, SC-003 |
| 5.11 | Sin scripts, repetir 5.3 | Igual: los filtros aplicados se quitan con enlaces | NFR-003 |

### HU-06 — Detalles

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 6.1 | Cualquier detalle | Título con la entidad e insignia al lado; datos en lista; acciones a la derecha (escritorio) o debajo a todo el ancho (360 px) | AC-6.1 |
| 6.2 | Panel con un bloque listo y otro sin cargar | Solo el listo tiene botón principal ("Revisar y publicar"); "Editar" secundario | AC-6.2, SC-010 (después del cierre) |
| 6.3 | Panel | Cada modalidad es una sección con título y separador; sin tarjetas anidadas | AC-6.3 |
| 6.4 | Detalle de extracción | Título "Extracción del ‹fecha y hora›", resumen en lista de datos, tablas con el aspecto común | AC-6.4 |
| 6.5 | Sorteo de una extracción | Premios de una modalidad en una tabla (categorías en filas); a 360 px, tarjeta por categoría | AC-6.5 |
| 6.6 | Comparar insignias entre pantallas | Un solo estilo, sin partirse; completitud con la misma forma en todas | AC-6.6 |
| 6.7 | Detalle de jugada | Aciertos una sola vez por modalidad | AC-6.7 |
| 6.8 | Extracción terminada con error | Aviso de error, no informativo | AC-6.8 |
| 6.9 | Historial vacío; sorteo sin modalidades | Estado vacío común | AC-6.9 |

### HU-07 — Consultas públicas

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 7.1 | Resultados y `/resultados/buscar/` | Un bloque "Buscar un sorteo", botones "Buscar por número" y "Buscar por fecha", siempre arriba del resultado | AC-7.1 |
| 7.2 | Buscar 9999 | "No hay un sorteo N.º 9999" + "Ver todos los sorteos" | AC-7.2 |
| 7.3 | Estadísticas: cambiar modalidad y período | "Aplicar" en el grupo del período; "Consultar" solo para el número | AC-7.3, SC-011 (después del cierre) |
| 7.4 | Tabla de frecuencias a 1280 px con número consultado | Tabla compacta; fila entera resaltada | AC-7.4 |
| 7.5 | Gráfico a 360 px | Rótulos legibles (≥ 12 px) sin ampliar; la tabla sigue presente | AC-7.5 |
| 7.6 | Resultados | Último sorteo primero, después la búsqueda y al final "Todos los sorteos" | AC-7.6 |

### HU-08 — Navegación y vocabulario

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 8.1 | Administración → Administrar sorteos → un sorteo → Modificar sorteo; y → Administrar permisos → Quitar permiso; volver con "Volver" | En cada pantalla, ruta + "Volver" al nivel anterior con su nombre ("← Sorteo N.º 3319") y título = último nivel | AC-8.1, FR-021 |
| 8.2 | Seguir "Extraer sorteo" y "Cargar a mano" | "Extracción histórica" y "Cargar a mano" iguales en ruta, título y "Volver" (el botón "Extraer sorteo" es la excepción aprobada) | AC-8.2, RN-12 |
| 8.3 | 360 px, panel del sorteo | Ruta y "Volver" visibles; bloque ruta + volver + título más bajo que en la captura de antes | AC-8.3 |
| 8.4 | Formularios de premios, números y carga | Forma neutra, sin voseo ni usted | AC-8.4 |
| 8.5 | Selector de archivos; subir un archivo de 5.000.000 bytes | "5 MB por archivo" y "50 MB por lote"; el archivo se acepta | AC-8.5 |

### HU-09 — Renovación visual

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 9.1 | Resultados, detalle de jugada, "Administrar sorteos" y una confirmación en claro, oscuro y "Según el dispositivo"; comparar con capturas de antes | Claro cálido casi blanco; oscuro grafito sin tinte azul; principal azul con texto blanco en ambos | AC-9.1, AC-9.2 |
| 9.2 | Botones e insignias | Botones en píldora; insignias rectangulares de esquinas suaves, sin borde | AC-9.3 |
| 9.3 | Tarjetas, menú ⋮, Toast, diálogo | Tarjetas con borde fino sin sombra; sombra solo en lo que flota | AC-9.4 |
| 9.4 | Encabezado global y tablas | Encabezado sobre el fondo con línea inferior y un indicador de sección; tablas sin banda en el encabezado | AC-9.5, AC-9.6 |
| 9.5 | Títulos y bolillas | Tres niveles de título en seminegrita (600); bolillas más grandes solo en Últimos resultados y comparación de jugada | AC-9.7, AC-9.8 |
| 9.6 | Prueba visual de tipografía (capturas de bolillas, tabla de premios y navegación, sistema vs. candidata) | El responsable elige; la elegida se ve igual en las dos interfaces y en Windows, Android e iOS; con la fuente bloqueada se ve la del sistema sin saltos | AC-9.9, R-17 |
| 9.7 | En Resultados, "Administrar sorteos" y una confirmación, en claro y en oscuro: medir con el verificador de contraste el texto común, el texto secundario, un enlace, un borde de campo y el foco | Texto ≥ 4,5:1; bordes de campos, iconos y foco ≥ 3:1. Complemento automático: `npm run test -w ui` mide todos los pares | AC-9.10, SC-008 |

### HU-10 — Listado público paginado

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 10.1 | Sin sesión, 105 sorteos: Resultados → página 2 de "Todos los sorteos" | "Sorteos 21 a 40 de 105"; la dirección dice `?pagina=2#todos-los-sorteos`; la vista queda en el título del listado y la siguiente Tab parte de él (NVDA lee desde el título) | AC-10.1, AC-10.5 |
| 10.2 | Recargar, "Atrás", compartir la dirección | La misma página | AC-10.2 |
| 10.3 | `?pagina=99`, `?pagina=0`, `?pagina=abc` | Última página; primera; primera | AC-10.3 |
| 10.4 | Página 3 | "Últimos resultados" y la búsqueda iguales que en la primera | AC-10.4 |
| 10.5 | 1 sorteo publicado o ninguno | Sin paginación; sin sorteos, el estado vacío de [003] | Casos límite |

### HU-11 — Entrada de Administración

| # | Escenario | Resultado esperado | Criterios |
|--:|-----------|--------------------|-----------|
| 11.1 | Con 3 sorteos listos y 2 con errores: abrir Administración | "3 listos para publicar · 2 con errores bloqueantes"; "Administrar permisos": "N cuentas administradoras" | AC-11.1 |
| 11.2 | Pulsar "3 listos para publicar" | "Administrar sorteos" filtrado por "Listo para publicar", filtro aplicado visible, total 3 | AC-11.2 |
| 11.3 | Publicar un bloque y volver | El dato cambió | AC-11.3 |
| 11.4 | Sin listos ni errores | "Sin pendientes" en gris, sin enlace; una cantidad en 0 no es enlace | AC-11.4 |
| 11.5 | Sin scripts y con NVDA | Enlaces comunes; el nombre empieza con el texto visible y dice qué abren | AC-11.5 |
| 11.6 | Con 1.000 sorteos (`preparar_e2e --sorteos 1000`), abrir Administración | Se muestra en 2 s o menos | NFR-007 |

## 5. Cierre de cada etapa

1. Pruebas automáticas de § 3 en verde (resultado pegado en la tarea).
2. Capturas a 360 y 1280 px revisadas (`CLAUDE.md` § Diseño) y comparadas con las de antes.
3. Auditoría `web-design-guidelines` de los archivos de interfaz cambiados, sin hallazgos abiertos (o con su justificación).
4. Escenarios manuales de la historia en las dos interfaces, con y sin scripts, ambos temas.
5. Ninguna publicación en la misma ventana que una conmutación de [003] (R-28).
