# Auditoría integral de UI/UX — QUINI_6

**Fecha**: 30/11/2026 · **Rama inspeccionada**: `main` (commit `dd5409f`) · **Alcance**: diagnóstico, sin cambios de código
**Evidencia**: capturas en [`capturas-2026-11-30/`](capturas-2026-11-30/) (28 recortes seleccionados); las 400 capturas de página completa y las mediciones quedaron fuera del repositorio (ver § 2.6).

---

## 1. Resumen ejecutivo

### Estado general

QUINI_6 tiene una **base técnica de interfaz sólida**: tokens con contraste AA medido en ambos temas, foco visible, "Saltar al contenido", tema oscuro coherente, tablas que se apilan en tarjetas por debajo de 768 px y **ningún desplazamiento horizontal** en las 400 capturas (40 estados de pantalla × 2 implementaciones × 360/768/1280 px × claro/oscuro). axe no encontró incidencias de contraste en ninguno de los dos temas. Django y Next.js son **prácticamente idénticos** (34 de 40 estados con el mismo alto, encabezados y botones a 1280 px).

Lo que falla no es el sistema de tokens, sino **la composición de las pantallas**. Cada feature (001, 002, 003, 004) resolvió sus pantallas con criterios propios, y el resultado se nota en exactamente lo que el responsable sospechaba: filtros resueltos de cuatro maneras, confirmaciones de cinco maneras, varias acciones principales compitiendo y listados de administración con una densidad que los vuelve difíciles de recorrer.

### Principales problemas

1. **Crítico — El formulario de premios está roto visualmente en las dos implementaciones** (UX-FOR-01). Los 4 campos de cada categoría se apilan en la columna "Ganadores" y las columnas de importes quedan vacías; como los rótulos están ocultos a la vista, una persona sin lector de pantalla no puede saber qué importe va en cada campo. Las pruebas E2E no lo detectan porque ubican los campos por su etiqueta accesible.
2. **Cuatro patrones distintos de filtro** para el mismo problema (UX-FIL-01), uno de ellos con envío automático al cambiar un desplegable (UX-FIL-04) y otro (Estadísticas) donde el único botón para aplicar la modalidad y el período está dentro del bloque "Consultar un número" (UX-FIL-02).
3. **"Administrar sorteos" es muy difícil de recorrer** (UX-TAB-01): la columna "Modalidad" dibuja hasta 10 insignias por fila; con 24 sorteos la página mide 5.698 px a 1280 px y 14.313 px a 360 px. Con los 50 por página que fija [004] AC-6.1, cada página superaría los 12.000 px en escritorio.
4. **La navegación parte palabras a 768–880 px** con sesión iniciada ("Resulta/dos", "Administra/ción"), y lo mismo pasa dentro de las tablas ("Resultad/os pendient/es") (UX-NAV-01).
5. **Jerarquía de acciones difusa**: hasta tres botones principales en una pantalla (UX-ACC-01); en el panel del sorteo, el paso siguiente ("Revisar y publicar") tiene la misma apariencia que "Editar" (UX-ACC-02).

### Nivel de consistencia visual

| Aspecto | Nivel | Comentario |
|---------|:-----:|------------|
| Color, contraste y temas | Alto | Solo tokens semánticos; AA en ambos temas; sin incidencias de axe |
| Encabezado, pie y navegación global | Alto | Idénticos en todas las pantallas y en ambas implementaciones |
| Componentes base (botón, campo, aviso, insignia) | Medio | Bien definidos en `ui/variantes.json`, pero conviven con estilos de dominio (`.estado`) y estilos en línea |
| Composición de pantallas (encabezado, acciones, filtros, confirmaciones) | **Bajo** | Cada pantalla resuelve el mismo problema a su manera |
| Paridad Django ↔ Next.js | Alto | 3 diferencias confirmadas y 2 pendientes de verificar (§ 5.3) |

### Principales oportunidades

- Formalizar **cinco patrones de pantalla** (listado con filtros, detalle, formulario, estado vacío, confirmación) en `ui/patrones.md`, que todavía no existe (§ 6).
- Reducir la densidad del listado de sorteos con un **resumen compacto por modalidad**, sin perder información (UX-TAB-01).
- Unificar la **barra de filtros**: misma ubicación, agrupación de rangos, botón "Aplicar" explícito y filtros activos visibles como chips que se quitan de a uno (§ 9.6).
- Una regla clara de **acción principal**: una por pantalla, arriba a la derecha del título en escritorio y a todo el ancho en el teléfono (RN-11).

---

## 2. Alcance y metodología

### 2.1 Pantallas inspeccionadas

33 pantallas existentes; **29 inspeccionadas visualmente** en las dos implementaciones y **4 solo por código** (§ 3). Se recorrieron 40 estados (por ejemplo, el listado de sorteos sin filtros, filtrado y con error de validación).

### 2.2 Implementaciones revisadas

- **Django** (plantillas de `templates/`), en `runserver` local sobre una **copia** de la base E2E.
- **Next.js** (`frontend/`), en `next dev` (puerto 3000) contra el mismo Django, sin Caddy. Las cookies de sesión se comparten por host, así que las pantallas privadas se vieron con la misma sesión.

### 2.3 Viewports y temas

360, 768 y 1280 px en tema claro; 360 y 1280 px en tema oscuro (emulando `prefers-color-scheme: dark`, es decir, "Según el dispositivo"). A 768 px solo se revisó el tema claro.

### 2.4 Herramientas

- Playwright (ya instalado en `e2e/`) con un guion propio de solo lectura (solo solicitudes GET, salvo el ingreso).
- axe-core (`@axe-core/playwright`, ya instalado) con las etiquetas `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` y `wcag22aa` a 360 y 1280 px en tema claro, y la regla `color-contrast` en tema oscuro.
- Mediciones automáticas por captura: ancho de desplazamiento frente a ancho visible, alto de la página, encabezados, botones visibles y su tamaño.
- Storybook: la compilación existente (`frontend/storybook-static/`, del 22/11) servida en local; se capturaron 7 historias.

### 2.5 Skills utilizadas

- **`web-design-guidelines`** (obligatoria): se leyó `SKILL.md` y `references/command.md` (versión fijada en el commit `434b7f9`) y se aplicaron sus reglas a las plantillas, los componentes de React y el CSS de `ui/`. Sus observaciones están integradas en los hallazgos (marcadas con **[WIG]**) y resumidas en § 7.4.
- **`frontend-design`**: como criterio para evaluar la dirección visual, la jerarquía, la tipografía y la redacción de la interfaz (§ 9). Se usó con la restricción del pedido: aplicación de datos, no landing, y sin contradecir el sistema existente.
- No se usaron `react-best-practices`, `api-design-principles` ni `ponytail`.

### 2.6 Datos y entorno (sin modificar el repositorio)

- Base de datos: **copia de `e2e.sqlite3`** en una carpeta temporal fuera del repositorio. A esa copia le faltaba la migración `resultados.0004_publicacion_lote` ("Administrar sorteos" y "Eliminar sorteo" respondían 500); **con la aprobación explícita del responsable** se aplicó esa migración **solo a la copia temporal**. `e2e.sqlite3` y `db.sqlite3` no se tocaron.
- Cuentas: las de prueba de `e2e/.credenciales.json` (`admin`, `usuaria`, `sinjugadas`). No se cambiaron permisos ni datos: solo se navegó con GET.
- CSS de Django: `static/css/app.css` (compilado e ignorado por git) estaba desactualizado respecto de las plantillas (1,5 KB menos). En lugar de regenerarlo, se compiló una copia en la carpeta temporal y se la inyectó en el navegador al interceptar la solicitud. El archivo del repositorio no se modificó.
- Las 400 capturas de página completa, los guiones y el JSON con las mediciones quedaron en la carpeta temporal de la sesión; al repositorio se incorporaron solo 28 recortes de evidencia.

### 2.7 Documentación consultada

`.specify/memory/constitution.md` (v1.3.1) · `CLAUDE.md` · `specs/README.md` · `specs/003-modernizacion-ui-ux/spec.md` (HU-01 a HU-14, RN-05 a RN-12) · `plan.md` · `contracts/componentes.md`, `contracts/tokens.md` y `contracts/rutas.md` · `specs/004-administracion-carga-csv/spec.md` (HU-06 a HU-09) y `contracts/componentes.md` · `specs/001-quini6-mvp/spec.md` (historias) · `ui/tokens.css`, `ui/variantes.json`, `ui/base.css` y `ui/dominio.css` · `e2e/apoyo/*.ts` y la lista de `e2e/recorridos/`.

### 2.8 Limitaciones

1. **Next.js se vio en modo desarrollo**: la compilación existente (`frontend/.next`, del 22/11) es anterior a la 004. En `next dev` la hidratación del cliente **no se completó de forma observable** (el socket de recarga en caliente falla a través de `proxy.ts`, y los campos de fecha siguieron como `<input type="date">` nativo después de 6 s). Las capturas de Next.js representan el dibujo del servidor (equivalente a la versión sin scripts). Las mejoras con scripts de Next.js quedan **pendientes de verificación**.
2. **No se usó Caddy**: no se verificó la conmutación por `QUINI6_RUTAS_NEXT` ni la cabecera `X-Interfaz`.
3. **Datos de prueba limitados**: 24 sorteos; ninguno supera la página de 50, así que la paginación numerada de "Administrar sorteos" solo se vio en el código y en Storybook. Las tres jugadas de prueba pertenecen a sorteos publicados, por lo que "Editar jugada" y "Eliminar jugada" redirigen al detalle.
4. **Pantallas que requieren un POST** (detalle de una carga, confirmación y avance de una publicación en lote, "Volver al formulario") no se abrieron para no modificar datos.
5. **Interacciones con teclado y lector de pantalla** (menús ⋮, calendario, diálogos, toasts): no se recorrieron manualmente; siguen pendientes T145 y T233 (NVDA) del responsable.
6. Las capturas se tomaron con Chromium sin interfaz en Windows. Los textos propios del navegador (por ejemplo, "Choose Files" del selector de archivos o el formato `mm/dd/yyyy` del campo de fecha nativo) dependen del idioma del navegador, no de la aplicación.

---

## 3. Inventario de pantallas

**Implementación actual**: con la configuración del repositorio (`compose.yaml`: `QUINI6_RUTAS_NEXT` por defecto `/_sin-rutas-next/`), **todas las pantallas las atiende Django**. Next.js tiene implementadas todas las pantallas de esta tabla, pero solo responde en el entorno de pruebas cuando su ruta se agrega a `QUINI6_RUTAS_NEXT` (Etapa 3 de [003] pendiente).

| # | Pantalla | Ruta | Área | Atiende hoy | Next.js | Inspección |
|--:|----------|------|------|:-----------:|:-------:|------------|
| 1 | Inicio | `/` | Pública | Django (redirige a `/resultados/`) | Sí | Visual (igual a 2) |
| 2 | Resultados (últimos + todos los sorteos) | `/resultados/` | Pública | Django | Sí | Visual, ambas |
| 3 | Buscar sorteos | `/resultados/buscar/` | Pública | Django | Sí | Visual, ambas (con y sin coincidencias) |
| 4 | Detalle de sorteo | `/resultados/<n>/` | Pública | Django | Sí | Visual, ambas |
| 5 | Estadísticas | `/estadisticas/` | Pública | Django | Sí | Visual, ambas (con número consultado) |
| 6 | Ingresar | `/ingresar/` | Pública | Django | Sí | Visual, ambas |
| 7 | Crear cuenta | `/registrarse/` | Pública | Django | Sí | Visual, ambas |
| 8 | Página inexistente (404) | — | Pública | Django | Sí | Visual; **Next.js en blanco** (UX-PAR-01) |
| 9 | Acceso restringido (403) | — | Todas | Django | Sí | Visual, ambas |
| 10 | Mis jugadas | `/mis-jugadas/` | Usuario | Django | Sí | Visual, ambas (con datos y vacía) |
| 11 | Registrar jugada | `/mis-jugadas/nueva/` | Usuario | Django | Sí | Visual, ambas |
| 12 | Detalle de jugada y comparación | `/mis-jugadas/<id>/` | Usuario | Django | Sí | Visual, ambas |
| 13 | Editar jugada | `/mis-jugadas/<id>/editar/` | Usuario | Django | Sí | **Solo código** (las jugadas de prueba no son editables) |
| 14 | Eliminar jugada | `/mis-jugadas/<id>/eliminar/` | Usuario | Django | Sí | **Solo código** (ídem) |
| 15 | Administración (entrada) | `/administracion/` | Admin | Django | Sí | Visual, ambas |
| 16 | Administrar sorteos | `/administracion/concursos/` | Admin | Django | Sí | Visual, ambas (sin filtros, filtrado, con error; menú ⋮ abierto) |
| 17 | Panel del sorteo | `/administracion/concursos/<n>/` | Admin | Django | Sí | Visual, ambas (publicado y con borrador) |
| 18 | Números de una modalidad | `…/<modalidad>/numeros/` | Admin | Django | Sí | Visual, ambas |
| 19 | Premios de una modalidad | `…/<modalidad>/premios/` | Admin | Django | Sí | Visual, ambas |
| 20 | Publicar bloque | `…/<bloque>/publicar/` | Admin | Django | Sí | Visual, ambas |
| 21 | Modificar sorteo | `…/<n>/modificar/` | Admin | Django | Sí | Visual, ambas |
| 22 | Historial del sorteo | `…/<n>/historial/` | Admin | Django | Sí | Visual, ambas (vacío) |
| 23 | Eliminar sorteo | `…/<n>/eliminar/` | Admin | Django | Sí | Visual, ambas |
| 24 | Cargar a mano | `/administracion/concursos/nuevo/` | Admin | Django | Sí | Visual, ambas |
| 25 | Cargar sorteo (CSV) | `/administracion/cargas/` | Admin | Django | Sí | Visual, ambas (sin cargas anteriores) |
| 26 | Detalle de una carga | `/administracion/cargas/<id>/` | Admin | Django | Sí | **No inspeccionada** (requiere subir un archivo) |
| 27 | Publicación en lote (confirmación, avance, resumen) | `/administracion/concursos/publicaciones/<id>/` | Admin | Django | Sí | **No inspeccionada** (requiere POST) |
| 28 | Extracción histórica | `/administracion/extracciones/` | Admin | Django | Sí | Visual, ambas |
| 29 | Detalle de extracción | `/administracion/extracciones/<id>/` | Admin | Django | Sí | Visual, ambas (terminada y en curso) |
| 30 | Sorteo de una extracción | `…/<id>/sorteos/<n>/` | Admin | Django | Sí | Visual, ambas |
| 31 | Eliminar extracción | `…/<id>/eliminar/` | Admin | Django | Sí | Visual, ambas (página completa, sin el diálogo) |
| 32 | Administrar permisos | `/administracion/permisos/` | Admin | Django | Sí | Visual, ambas (historial vacío) |
| 33 | Quitar permiso | `/administracion/permisos/<id>/quitar/` | Admin | Django | Sí | Visual, ambas (página completa) |

---

## 4. Hallazgos detallados

**Convenciones.** *Tipo*: **Confirmado** (evidencia directa en la interfaz o en el código) · **Oportunidad** (funciona, pero hay una presentación mejor) · **Pendiente** (sin evidencia suficiente). *Afecta*: D = Django, N = Next.js. **[WIG]** = regla de `web-design-guidelines`. Las rutas de archivo son relativas a la raíz del repositorio.

### Resumen por severidad

| Severidad | Confirmados | Oportunidades | Pendientes | Total |
|-----------|:-----------:|:-------------:|:----------:|:-----:|
| Crítica | 1 | 0 | 0 | **1** |
| Alta | 4 | 0 | 1 | **5** |
| Media | 22 | 2 | 1 | **25** |
| Baja | 13 | 3 | 3 | **19** |
| **Total** | **40** | **5** | **5** | **50** |

---

### 4.1 Formularios

#### UX-FOR-01 — Formulario de premios: las columnas no se corresponden con los campos · **Crítica** · Confirmado · D + N

- **Pantalla**: Premios de una modalidad (`/administracion/concursos/<n>/<modalidad>/premios/`).
- **Evidencia**: [01-premios-tabla-rota-1280.jpg](capturas-2026-11-30/01-premios-tabla-rota-1280.jpg). A 1280 px, los encabezados "Ganadores · Importe destinado · Importe individual · Pozo vacante" se dibujan en una fila, pero los 4 campos de cada categoría quedan apilados bajo "Ganadores"; las otras tres columnas, vacías. Igual en Next.js (mismo alto, 1697 px).
- **Causa**: cada `<td>` lleva la clase `campo` ([templates/resultados/admin/premios.html:22](../../templates/resultados/admin/premios.html#L22), [frontend/src/app/administracion/concursos/_componentes/formulario-django.tsx:316](../../frontend/src/app/administracion/concursos/_componentes/formulario-django.tsx#L316)), y `.campo { display: grid }` ([ui/dominio.css](../../ui/dominio.css), "Campos de formulario") hace que la celda deje de ser una celda de tabla. El navegador agrupa las celdas consecutivas en una sola celda anónima.
- **Impacto**: la persona administradora no puede saber qué campo corresponde a qué dato. Los rótulos existen, pero son `visualmente-oculto`. Riesgo directo de cargar un importe en el campo equivocado, en la pantalla donde la Constitución (VIII) exige más exactitud. Los guiones E2E (`getByLabel`) no lo detectan.
- **Recomendación**: que el `<td>` no reciba `display: grid` (la clase `campo` en un envoltorio interno o una variante de celda). Agregar una comprobación visual (captura o verificación de columnas) al guion E2E de premios. *Solo presentación.*

#### UX-FOR-02 — Formulario de números: rótulos partidos y desalineados · **Media** · Confirmado · D (N con el mismo alto medido)

- **Evidencia**: [14-formulario-numeros-1280.jpg](capturas-2026-11-30/14-formulario-numeros-1280.jpg). "Número 2" a "Número 6" se parten en dos líneas y sus campos quedan 12 px más abajo que "Número 1".
- **Causa**: `style="width:4.5rem"` en cada campo y `style="justify-content:flex-start"` que anula la clase `justify-between` del mismo elemento ([templates/resultados/admin/numeros.html:14-16](../../templates/resultados/admin/numeros.html#L14-L16)). **[WIG]** contenido largo sin tratamiento.
- **Impacto**: el formulario que carga los números oficiales se ve descuidado y desordenado.
- **Recomendación**: una rejilla de 6 columnas iguales (3 a 360 px) con rótulos de una línea ("N.º 1" o el rótulo arriba del grupo y "1"…"6" en cada campo, que la persona usuaria entiende igual). *Solo presentación.*

#### UX-FOR-03 — Disparadores de "Marcar como Observado / en revisión / Corregir" sin estilo · **Media** · Confirmado · D + N

- **Evidencia**: [11-panel-sorteo-1280.jpg](capturas-2026-11-30/11-panel-sorteo-1280.jpg). Son `<details><summary>` nativos con el triángulo del navegador, sin borde ni alto de control, debajo de botones de 44 px ([templates/resultados/admin/_form_motivo.html](../../templates/resultados/admin/_form_motivo.html)). Los errores de esos formularios se muestran sin el icono que usa `Field` (`<p class="error">` sin `circle-x`).
- **Impacto**: acciones con consecuencias (observar, marcar en revisión, iniciar una corrección) se ven como texto suelto; no se reconocen como acciones y su objetivo táctil es menor que 44 px.
- **Recomendación**: presentarlas con el mismo componente que el resto de las acciones secundarias (botón que despliega el formulario, sin scripts sigue siendo `<details>`) y usar `Field` para el motivo. *Solo presentación.*

#### UX-FOR-04 — Selector de archivos nativo sin estilo · **Media** · Confirmado · D + N

- **Evidencia**: [15-cargar-sorteo-1280.jpg](capturas-2026-11-30/15-cargar-sorteo-1280.jpg). El control se ve como texto plano, sin borde ni botón de 44 px, entre un rótulo y el botón principal "Revisar archivos" ([templates/ui/_selector_archivos.html](../../templates/ui/_selector_archivos.html), mismo marcado en [frontend/src/components/selector-archivos.tsx](../../frontend/src/components/selector-archivos.tsx)).
- **Impacto**: en la pantalla de carga, el control más importante es el menos visible; no se distingue como un objetivo táctil.
- **Recomendación**: dar estilo a `::file-selector-button` con la variante `secundario` y un área de selección con borde punteado, sin abandonar el control nativo (NFR-003, sin scripts). *Solo presentación.*

#### UX-FOR-05 — "Cancelar" con tres apariencias · **Baja** · Confirmado · D + N

- **Evidencia**: enlace de texto junto al botón principal en Registrar jugada, Números, Premios, Cargar a mano, Modificar, Publicar y Eliminar sorteo ([13c](capturas-2026-11-30/13c-confirmar-publicar-1280.jpg), [12a](capturas-2026-11-30/12a-eliminar-sorteo-django-1280.jpg)); botón secundario en Eliminar extracción, Quitar permiso y Eliminar jugada ([13a](capturas-2026-11-30/13a-confirmar-eliminar-extraccion-1280.jpg), [13b](capturas-2026-11-30/13b-confirmar-quitar-permiso-1280.jpg)); en la historia `ConfirmDialog` de Storybook, enlace con marco de foco.
- **Impacto**: la misma salida se ve distinta en cada pantalla; en las confirmaciones destructivas, el enlace de texto tiene poco peso frente al botón rojo.
- **Recomendación**: "Cancelar" siempre como botón `secundario` (o `fantasma`) a la izquierda de la acción, en formularios y confirmaciones. *Solo presentación.*

#### UX-FOR-06 — Espaciado roto en la grilla de "Registrar jugada" · **Baja** · Confirmado · D

- **Evidencia**: `style="margin-top:var(--espacio-3)"` ([templates/jugadas/formulario.html:38](../../templates/jugadas/formulario.html#L38)); `--espacio-3` no existe en `ui/tokens.css`, así que "Número / Agregar" queda pegado a la grilla (visible a 360 px).
- **Recomendación**: reemplazar por una utilidad de la escala (múltiplos de 4 px). *Solo presentación.*

---

### 4.2 Filtros y listados

#### UX-FIL-01 — Cuatro patrones de filtro distintos para el mismo problema · **Alta** · Confirmado · D + N

| Pantalla | Ubicación | Contenedor | Aplicar | Limpiar | Filtros activos | Paginación |
|----------|-----------|------------|---------|---------|-----------------|------------|
| Administrar sorteos ([03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg)) | Debajo de dos botones principales | Tarjeta plegable `<details>` "Filtros (n aplicados)" | "Aplicar filtros" (**principal**) | "Quitar filtros" (secundario con icono) | Texto gris pequeño **fuera** de la tarjeta ("Filtros: año 2026") | Números de página |
| Extracción histórica ([06](capturas-2026-11-30/06-filtro-extracciones-1280.jpg)) | Debajo del formulario de inicio y del título "Extracciones anteriores" | Sin tarjeta | **Envío automático al cambiar** + "Filtrar" (secundario) | Solo en el estado vacío ("Limpiar filtros") | Texto a la derecha del botón | "Página N de M" |
| Estadísticas ([07](capturas-2026-11-30/07-estadisticas-formulario-1280.jpg)) | Debajo de un aviso | Tarjeta fija | "Consultar", **dentro del bloque del número** (UX-FIL-02) | No existe | Encabezado del resultado | — |
| Resultados y búsqueda ([09](capturas-2026-11-30/09-resultados-1280.jpg)) | Entre "Últimos resultados" y el listado; en `/buscar/`, **debajo** del resultado | Tarjeta con dos formularios | Dos botones "Buscar" iguales | "Limpiar filtros" solo en el estado vacío | Título "Sorteos del …" | Sin paginación |

- **Impacto**: la persona no puede transferir lo aprendido de una pantalla a otra. Con el mismo objetivo (acotar un listado), cambian la posición, el contenedor, el nombre de las acciones, el modo de aplicar y el modo de ver qué está aplicado. Algunas diferencias tienen justificación (Estadísticas es una consulta, no un listado), pero ninguna está documentada.
- **Recomendación**: formalizar el patrón "Listado con filtros" (§ 6.2) y aplicarlo a Administrar sorteos y Extracción histórica. Estadísticas y la búsqueda pública adoptan sus reglas comunes (ubicación, botón "Aplicar" explícito y filtros activos visibles), con la composición propia de una consulta. *Solo presentación*, salvo los chips para quitar un filtro de a uno, que necesitan una línea de spec.

#### UX-FIL-02 — Estadísticas: el único botón para aplicar modalidad y período está en "Consultar un número" · **Alta** · Confirmado · D + N

- **Evidencia**: [07-estadisticas-formulario-1280.jpg](capturas-2026-11-30/07-estadisticas-formulario-1280.jpg); [templates/estadisticas/index.html:13-41](../../templates/estadisticas/index.html#L13-L41). El formulario tiene "Modalidad", "Desde", "Hasta" y los atajos arriba; debajo de una línea, el bloque "Consultar un número" con "Número" y el botón "Consultar" (con icono de gráfico). Es el único envío.
- **Impacto**: quien cambia la modalidad o escribe un período tiene que pulsar un botón que, por posición y agrupación, pertenece al número. [003] AC-7.4 pide que "Consultar un número" esté separado de los filtros del período. Esa separación está, pero dejó a los filtros del período sin su propio botón.
- **Recomendación**: un botón "Aplicar" en la fila del período (que en escritorio comparta la línea base con los campos, AC-7.2) y "Consultar" solo para el número; o un único botón al pie del formulario, fuera de los dos bloques. *Solo presentación* (los dos envían el mismo GET).

#### UX-FIL-03 — "Administrar sorteos": la composición de los filtros no agrupa los rangos ni muestra bien lo aplicado · **Media** · Confirmado · D + N

- **Evidencia**: [03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg), [05](capturas-2026-11-30/05-filtros-sorteos-error-360.jpg), [02](capturas-2026-11-30/02-navegacion-palabras-partidas-768.jpg).
  - Los pares de rango quedan partidos entre filas: a 1280 px, "Fecha desde" está en la fila 1 y "Fecha hasta" en la fila 2; a 768 px, "Número desde" y "Número hasta" quedan en filas distintas.
  - Los campos de fecha tienen un ancho fijo (`!w-40`) más angosto que las demás columnas de la rejilla.
  - El resumen de filtros activos es texto gris de 14 px fuera de la tarjeta, sin forma de quitar un filtro de a uno.
  - Plegado, el bloque es una barra "▸ Filtros" que no indica qué se puede filtrar.
  - A 360 px, "Aplicar filtros" no ocupa el ancho, mientras que "Extraer sorteo" y "Cargar sorteo", justo encima, sí.
- **Impacto**: con 7 campos, la persona recorre una rejilla sin orden semántico y le cuesta confirmar qué está aplicado ([004] AC-6.6 lo cumple, pero de forma poco visible).
- **Recomendación**: agrupar en tres grupos ("Sorteo": año + número desde/hasta; "Fecha del sorteo": desde/hasta; "Situación": estado + revisión), cada rango en un `fieldset` con su leyenda; filtros activos como chips debajo del título del listado, junto al total; botones al pie del formulario, "Aplicar" a todo el ancho en el teléfono. *Solo presentación* (los chips que quitan un filtro son enlaces GET; conviene registrarlo en la spec).

#### UX-FIL-04 — Extracción histórica: el filtro de estado se envía solo al cambiar · **Media** · Confirmado (código) / impacto pendiente · D + N

- **Evidencia**: `onchange="this.form.requestSubmit()…"` ([templates/extracciones/_pantalla.html:35](../../templates/extracciones/_pantalla.html#L35)); Next.js replica el comportamiento ([frontend/src/app/administracion/extracciones/_componentes/filtro-estado.tsx](../../frontend/src/app/administracion/extracciones/_componentes/filtro-estado.tsx)). También está el botón "Filtrar", que con scripts queda redundante.
- **Impacto**: es un cambio de contexto al modificar un control (WCAG 3.2.2). En Chrome para Windows, recorrer un `<select>` cerrado con las flechas dispara `change` en cada opción, así que el formulario se enviaría con la primera flecha. No se probó con teclado en esta auditoría.
- **Recomendación**: quitar el envío automático y conservar "Filtrar", o convertirlo en una lista de enlaces o pestañas de estado ("Todas · En curso · Con error…"), que es el caso de uso real. *Solo presentación.*

#### UX-FIL-05 — La acción masiva "Publicar sorteos filtrados" queda separada de los filtros que la definen · **Media** · Oportunidad · D + N

- **Evidencia**: [03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg). El botón está alineado a la derecha del texto "Sorteos 1 a 12 de 12", debajo del resumen de filtros, y lejos de "Aplicar filtros". No anticipa cuántos sorteos abarca.
- **Impacto**: el alcance de la acción (todos los filtrados, no solo la página) depende de que la persona lea el texto del botón. [004] AC-8.1 se cumple, pero la relación filtro → acción no se ve.
- **Recomendación**: una barra de resultados con "Sorteos 1 a 12 de 12 · [chips de filtros] · Publicar los 12 sorteos filtrados". *Solo presentación* si el número ya está en la página (está: `rango.total`).

#### UX-FIL-06 — Búsqueda pública: dos formularios iguales, ubicación variable y vocabulario de filtro · **Media** · Confirmado · D + N

- **Evidencia**: [09](capturas-2026-11-30/09-resultados-1280.jpg). A 1280 px, "Número de sorteo" queda a la izquierda y "Fecha del sorteo" a la derecha, separados por unos 380 px (`justify-between`, con `style="align-items:flex-start"` en línea, [templates/resultados/_busqueda_form.html:3](../../templates/resultados/_busqueda_form.html#L3)). Hay dos botones "Buscar" con el mismo nombre accesible. En `/resultados/buscar/` el formulario aparece **debajo** del resultado; sin coincidencias, el estado vacío dice "Sin resultados para el filtro" y ofrece "Limpiar filtros" para una búsqueda.
- **Impacto**: el bloque parece dos controles sin relación. Un lector de pantalla anuncia dos "Buscar" iguales. El vocabulario no coincide con lo que la persona hizo (buscó, no filtró).
- **Recomendación**: un solo bloque "Buscar un sorteo" con los dos campos juntos (o pestañas "Por número / Por fecha") y un botón por campo con nombre propio ("Buscar por número", "Buscar por fecha"); el formulario siempre arriba del resultado; el estado vacío propio de la búsqueda: "No hay un sorteo N.º 9999" + "Ver todos los sorteos". *Presentación y textos del catálogo.*

#### UX-FIL-07 — Listado público "Todos los sorteos" sin paginación ni acotamiento · **Media** · Oportunidad · D + N

- **Evidencia**: `/resultados/?pagina=2` muestra lo mismo que la página 1. Con 24 sorteos, la página mide 6.829 px a 360 px ([10](capturas-2026-11-30/10-resultados-360.jpg)); la base de desarrollo tiene 105 sorteos, y el uso real, cientos.
- **Impacto**: en el teléfono, el listado público crece sin límite; encontrar un sorteo depende de la búsqueda.
- **Recomendación**: paginar (mismo `Pagination` que administración) o mostrar los últimos N con "Ver todos". **Requiere un cambio funcional**, a especificar ([001] no define la paginación pública).

#### UX-FIL-08 — Dos variantes de paginación · **Baja** · Oportunidad · D + N

- **Evidencia**: números de página en Administrar sorteos ([004] AC-6.1), "Página N de M" en Extracción histórica, Cargas y Permisos ([templates/ui/_paginacion.html](../../templates/ui/_paginacion.html), parámetro `numeros`).
- **Recomendación**: un solo `Pagination` con números en todos los listados de administración (ambas variantes están aprobadas; unificarlas requiere el visto bueno del responsable).

---

### 4.3 Tablas y presentación de datos

#### UX-TAB-01 — "Administrar sorteos": la columna "Modalidad" hace inmanejable el listado · **Alta** · Confirmado · D + N

- **Evidencia**: [03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg), [04](capturas-2026-11-30/04-listado-sorteos-360.jpg). Cada fila lista 5 modalidades con hasta 2 insignias ("Números ‹estado› · Premios ‹estado›"): 9 o 10 insignias por fila y 110 a 160 px de alto en escritorio; a 360 px, unos 530 px por tarjeta. Medido con 24 sorteos: **5.698 px a 1280, 10.272 a 768 y 13.541 a 360**. Con 50 por página ([004] AC-6.1), más de 12.000 px en escritorio y unos 27.000 en el teléfono. "Sin cargar" usa el ámbar de advertencia, así que una página de sorteos recién creados se ve casi entera "en alerta".
- **Impacto**: la columna que más ocupa no es la que guía la decisión. Esa es "Revisión" (HU-07), una insignia pequeña. Recorrer el listado, comparar sorteos o encontrar los que necesitan trabajo requiere mucho desplazamiento.
- **Recomendación**: conservar la columna (AC-7.1 pide "además de las columnas actuales"), pero mostrar un **resumen compacto** por sorteo, por ejemplo "7 de 9 bloques publicados · 2 sin cargar" o una minimatriz de 5×2 marcas con texto accesible, y dejar el detalle por bloque para el panel del sorteo. "Sin cargar" en la variante `neutral`, no en `warning`. *Presentación*; como cambia qué se ve en la fila, conviene aprobarlo en la spec de la feature de diseño.

#### UX-TAB-02 — Columnas de cifras alineadas a la derecha bajo encabezados alineados a la izquierda · **Media** · Confirmado · D + N

- **Evidencia**: [09](capturas-2026-11-30/09-resultados-1280.jpg), [17](capturas-2026-11-30/17-mis-jugadas-1280.jpg), [19](capturas-2026-11-30/19-detalle-extraccion-1280.jpg). "N.º 3320" y "02/12/2026" quedan a 150 y 130 px de su encabezado. La regla `table.apilable > tbody > tr > .cifras { text-align: right }` ([ui/dominio.css](../../ui/dominio.css), DataTable) alinea todo lo que tenga `cifras`, incluidos el número de sorteo y las fechas, mientras que los `<th>` llevan `text-left`.
- **Impacto**: la lectura por columna se rompe; parece que cada valor pertenece a la columna siguiente.
- **Recomendación**: separar "cifras tabulares" (`tabular-nums`, sin alineación) de "alinear a la derecha" (solo importes, cantidades y porcentajes, con el encabezado también a la derecha). *Solo presentación.*

#### UX-TAB-03 — Dos estilos de insignia y la misma información con formas distintas · **Media** · Confirmado · D + N

- **Evidencia**: [11](capturas-2026-11-30/11-panel-sorteo-1280.jpg), [17](capturas-2026-11-30/17-mis-jugadas-1280.jpg), [03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg).
  - `.estado` (borde `currentColor`, [ui/dominio.css](../../ui/dominio.css)) y `insignia` (sin borde, [ui/variantes.json](../../ui/variantes.json)) conviven en la misma pantalla ("Publicado" con borde junto a "Con advertencias" sin borde).
  - La completitud del sorteo es una insignia en Resultados y texto en negrita en Administrar sorteos.
  - "Premio pendiente de determinación" se parte en dos líneas dentro de la píldora a 1280 px.
- **Impacto**: la persona no puede aprender qué significa una forma; el sistema contradice RN-11 ("una única escala…").
- **Recomendación**: un único `StatusBadge` (variantes de `variantes.json`) para todos los estados; `.estado` pasa a ser un alias; `whitespace-nowrap` y textos cortos en las insignias. *Solo presentación.*

#### UX-TAB-04 — Tablas fuera del sistema DataTable · **Media** · Confirmado · D + N

- **Evidencia**: [19](capturas-2026-11-30/19-detalle-extraccion-1280.jpg), [25](capturas-2026-11-30/25-extraccion-sorteo-1280.jpg), [01](capturas-2026-11-30/01-premios-tabla-rota-1280.jpg). "Resumen" y "Fuentes utilizadas" (detalle de extracción) y las tablas "Dato / Valor" por categoría (sorteo de una extracción) usan encabezados centrados, sin tarjeta, con listas anidadas en celdas; cada categoría de premio es una tabla vertical de 4 filas. La página "Sorteo de una extracción" mide 10.565 px a 360.
- **Impacto**: la persona compara premios entre categorías recorriendo tablas apiladas; el aspecto difiere del resto de las tablas.
- **Recomendación**: "Resumen" como lista de datos (`dl.datos`) en tarjeta; premios de una modalidad en **una** tabla con las categorías como filas y los datos como columnas (como en el formulario de premios corregido), apilable a 360 px. *Solo presentación.*

#### UX-TAB-05 — Tabla de frecuencias: poca densidad y resaltado incompleto · **Baja** · Confirmado · D + N

- **Evidencia**: [07](capturas-2026-11-30/07-estadisticas-formulario-1280.jpg). A 1280 px, 3 columnas ocupan 1.200 px (la cifra queda a unos 950 px del número); 46 filas. El número consultado resalta solo su primera celda.
- **Recomendación**: limitar el ancho de la tabla (≈ 40 rem) o dividirla en dos o tres columnas de números en escritorio; resaltar la fila entera. *Solo presentación.*

#### UX-TAB-06 — Acciones por fila resueltas de dos maneras · **Baja** · Confirmado · D + N

- **Evidencia**: en Resultados y Mis jugadas, "Ver detalle →" invisible hasta pasar el cursor en escritorio; en Administrar sorteos, el número es el enlace y el ⋮ repite "Ver sorteo" con el icono `eye`, que la lista cerrada de iconos asigna a "Mostrar contraseña" ([contracts/componentes.md § 2](../../specs/003-modernizacion-ui-ux/contracts/componentes.md)); en Cargas, la fecha es el enlace y no hay ⋮.
- **Recomendación**: una regla: la fila entera abre el detalle (el primer dato es el enlace visible) y el ⋮ solo agrupa acciones que no sean "ver". *Solo presentación.*

---

### 4.4 Jerarquía visual, botones y acciones

#### UX-ACC-01 — Más de un botón principal por pantalla · **Media** · Confirmado · D + N

- **Evidencia**: Administrar sorteos tiene tres ("Extraer sorteo", "Cargar sorteo" y "Aplicar filtros", [03](capturas-2026-11-30/03-listado-sorteos-filtrado-1280.jpg)); Resultados, "Crear cuenta" en el encabezado más "Ver premios y detalle".
- **Contexto**: RN-11 ([003]) y `contracts/componentes.md § 3` piden un solo botón principal por pantalla; **[004] AC-3.2** pide "Extraer sorteo" y "Cargar sorteo" con la misma variante, uno junto al otro. **Es un conflicto entre dos specs aprobadas**, no un error de implementación.
- **Impacto**: tres azules plenos compiten; ninguno indica el paso siguiente.
- **Recomendación**: decidir (responsable) si "Extraer" y "Cargar" son las dos `secundario`, o un único principal "Agregar sorteos" con dos opciones; "Aplicar filtros", `secundario`. El botón del encabezado queda fuera de la regla (navegación global). *Presentación; requiere aprobación por el conflicto de specs.*

#### UX-ACC-02 — Panel del sorteo: encabezado saturado y paso siguiente sin jerarquía · **Media** · Confirmado · D + N

- **Evidencia**: [11-panel-sorteo-1280.jpg](capturas-2026-11-30/11-panel-sorteo-1280.jpg).
  - En una sola fila: `h1` + "Revisión: ‹insignia›" + "Modificar sorteo", "Ver historial" y "Ver página pública"; debajo, una línea de metadatos con puntos medios.
  - En cada bloque, "Editar" y "Revisar y publicar" (o "Publicar corrección") son iguales (secundarios).
  - Tarjetas anidadas (modalidad > bloque) con doble relleno y doble sombra.
  - Arriba, ruta de navegación + "← Sorteos" + título: tres filas antes del contenido.
- **Impacto**: es la pantalla de trabajo principal de la administración y no responde "¿qué hago ahora?".
- **Recomendación**: (1) encabezado de dos niveles: título + insignia de revisión; debajo, los datos; acciones de página agrupadas a la derecha (o en un ⋮ "Más acciones" en el teléfono); (2) en cada bloque, el paso siguiente como `principal` **solo si el bloque está listo**; (3) bloques como secciones con separador, no tarjetas dentro de tarjetas. *Solo presentación.*

#### UX-ACC-03 — En el teléfono, los botones principales no ocupan el ancho · **Media** · Confirmado · D + N

- **Evidencia**: [16-mis-jugadas-360.jpg](capturas-2026-11-30/16-mis-jugadas-360.jpg) ("Registrar una jugada", pegado además a la primera tarjeta); Registrar jugada, Números, Premios, Cargar a mano, Aplicar filtros e Iniciar extracción. Sí ocupan el ancho en Administrar sorteos e Ingresar.
- **Impacto**: incumple RN-11 ("botones principales a todo el ancho y al alcance del pulgar") y es inconsistente entre pantallas.
- **Recomendación**: regla en el patrón: en `< sm`, el botón principal de la pantalla y el de cada formulario a todo el ancho; el secundario debajo. *Solo presentación.*

#### UX-ACC-04 — Confirmaciones: cinco composiciones diferentes · **Media** · Confirmado · D + N

| Confirmación | Contenedor | Título | Volver | Cancelar | Acción |
|--------------|-----------|--------|--------|----------|--------|
| Eliminar extracción ([13a](capturas-2026-11-30/13a-confirmar-eliminar-extraccion-1280.jpg)) | Tarjeta centrada (28 rem) | **`h2`, sin `h1`** | "← Extracción histórica" | Botón secundario (con foco) | Destructivo con icono |
| Quitar permiso ([13b](capturas-2026-11-30/13b-confirmar-quitar-permiso-1280.jpg)) | Tarjeta centrada | `h1` en forma de pregunta | **Sin BackLink** | Botón secundario (con foco) | Destructivo sin icono |
| Eliminar sorteo ([12a](capturas-2026-11-30/12a-eliminar-sorteo-django-1280.jpg)) | Página completa, sin tarjeta | `h1` pregunta | "← Volver a sorteos" | **Enlace de texto** | Destructivo con icono |
| Publicar bloque ([13c](capturas-2026-11-30/13c-confirmar-publicar-1280.jpg)) | Dos tarjetas a la izquierda | `h1` + `h2` | "← Sorteo N.º …" | Enlace de texto | Principal |
| Eliminar jugada (código, [templates/jugadas/eliminar.html](../../templates/jugadas/eliminar.html)) | Tarjeta a la izquierda | `h1` | **Sin BackLink** | Botón secundario | Destructivo sin icono |

- **Impacto**: una persona que confirma acciones irreversibles no encuentra los controles en el mismo lugar; el peso de "Cancelar" varía.
- **Recomendación**: patrón "Confirmación" único (§ 6.5). *Solo presentación.*

#### UX-ACC-05 — Entrada de Administración: tarjetas desalineadas y pantalla vacía · **Baja** · Oportunidad · D + N

- **Evidencia**: [21](capturas-2026-11-30/21-administracion-inicio-1280.jpg). Las dos tarjetas terminan a 1.103 px y el contenedor a 1.200 px; queda un hueco central irregular. El 70 % de la pantalla queda vacío.
- **Recomendación**: corregir la rejilla. Si el responsable lo aprueba, mostrar en cada tarjeta un dato de estado (por ejemplo, "3 sorteos listos para publicar"); eso es un **cambio funcional** que requiere spec.

---

### 4.5 Navegación y consistencia

#### UX-NAV-01 — Palabras partidas a la mitad en la navegación y en las tablas · **Alta** · Confirmado · D + N

- **Evidencia**: [02-navegacion-palabras-partidas-768.jpg](capturas-2026-11-30/02-navegacion-palabras-partidas-768.jpg). Con sesión de administrador, los enlaces miden 48 px de alto entre 768 y unos 880 px en las dos implementaciones (medido a 768 y 820; a 900, 44 px): "Resulta/dos", "Estadísti/cas", "Administra/ción". En la tabla, "Resultad/os pendient/es".
- **Causa**: `body { overflow-wrap: anywhere; }` ([ui/dominio.css](../../ui/dominio.css), capa base) aplicado a todo el documento, más el cambio a navegación horizontal en `md` (768 px), cuando todavía no hay espacio para cuatro secciones y el correo.
- **Impacto**: en tabletas y ventanas medianas, la navegación principal se lee mal y transmite descuido. Las pruebas a 768 px no lo detectan porque no hay desplazamiento horizontal.
- **Recomendación**: limitar `overflow-wrap: anywhere` a contenidos de usuario (correos, nombres de archivo, direcciones) y usar `break-words` en el resto; en la navegación, `whitespace-nowrap` y pasar al menú "Menú" hasta `lg` (o abreviar el correo antes). *Solo presentación.*

#### UX-NAV-02 — "Eliminar sorteo" (Django): el último nivel de la ruta de navegación está vacío · **Media** · Confirmado · D

- **Evidencia**: [12a](capturas-2026-11-30/12a-eliminar-sorteo-django-1280.jpg) frente a [12b](capturas-2026-11-30/12b-eliminar-sorteo-next-1280.jpg). Django muestra "Administración › Administrar sorteos ›" y nada más; Next.js, "… › Eliminar sorteo N.º 3319".
- **Causa**: `t_eliminar|add:" N.º "|add:concurso.numero` ([templates/resultados/admin/eliminar.html:6](../../templates/resultados/admin/eliminar.html#L6)): el filtro `add` de Django devuelve cadena vacía al sumar texto con un entero.
- **Impacto**: la persona no ve dónde está en una pantalla destructiva; también rompe AC-3.5 de [004] y la paridad.
- **Recomendación**: armar el texto con la clave del catálogo y el número como texto (`stringformat` antes de `add`, o un `{% msg %}` con parámetro). *Solo presentación.*

#### UX-NAV-03 — Títulos de página que no identifican la página · **Media** · Confirmado · D + N

- **Evidencia**:
  - El detalle de una extracción repite el `h1` del listado, "Extracción histórica de sorteos", mientras la ruta dice "Extracción del 08/11/2026 02:00" ([19](capturas-2026-11-30/19-detalle-extraccion-1280.jpg)).
  - "Cargar sorteo" es el `h1` de `/administracion/cargas/` y también de "Cargar a mano" (`/administracion/concursos/nuevo/`), cuya ruta dice "Cargar a mano".
  - "Eliminar extracción" no tiene `h1` (solo `h2` dentro de la tarjeta).
- **Impacto**: el título no confirma dónde está la persona; con lector de pantalla, la navegación por encabezados no distingue las páginas. **[WIG]** encabezados jerárquicos.
- **Recomendación**: el `h1` repite el último nivel de la ruta ("Extracción del 08/11/2026 02:00", "Cargar a mano", "Eliminar extracción"). *Presentación y textos del catálogo.*

#### UX-NAV-04 — Enlace "Volver" ausente o inconsistente · **Baja** · Confirmado · D + N

- **Evidencia**: sin BackLink en Cargar sorteo, Administrar permisos, Quitar permiso, Eliminar jugada y Detalle de carga ([templates/cargas/inicio.html](../../templates/cargas/inicio.html), [templates/cuentas/permisos.html](../../templates/cuentas/permisos.html)). `CLAUDE.md` [004] dice que toda pantalla bajo `/administracion/` lleva `RutaNavegacion` **y** su `BackLink`. El texto varía: "Sorteos" o "Volver a sorteos" para el mismo destino. En "Modificar sorteo", "← Sorteos" salta al listado aunque el nivel anterior de la ruta es "Sorteo N.º 3319".
- **Recomendación**: BackLink siempre presente, siempre hacia el nivel anterior de la ruta y con el nombre de ese nivel. *Solo presentación.*

#### UX-NAV-05 — Ruta de navegación + BackLink + título: tres filas antes del contenido · **Baja** · Oportunidad · D + N

- **Evidencia**: [11](capturas-2026-11-30/11-panel-sorteo-1280.jpg); unos 150 px a 1280 y 180 px a 360. Es una decisión aprobada ([004] y `CLAUDE.md`), no un defecto.
- **Recomendación**: si el responsable lo aprueba, a 360 px mostrar solo el BackLink (la ruta completa en escritorio), o integrar el BackLink en la misma línea que la ruta.

---

### 4.6 Responsive y accesibilidad

#### UX-A11Y-01 — Objetivos táctiles menores que 44 px en el teléfono · **Media** · Confirmado · D + N

- **Evidencia** (medido a 360 px): atajos de período "Año en curso", "Año anterior" y "Todo el historial" de **36 px** de alto (Estadísticas, Extracción histórica); "Crear cuenta" e "Ingresar" de la alternativa en Ingresar/Crear cuenta, de 36 px; botón "Abrir calendario" de 42 px de ancho.
- **Causa**: el tamaño `sm` de `Button` (`min-h-9`), que el contrato reserva para escritorio ("`sm` (solo escritorio)", [contracts/componentes.md](../../specs/003-modernizacion-ui-ux/contracts/componentes.md)), se usa también en el teléfono.
- **Impacto**: incumple NFR-001 (44 px); cumple el mínimo de WCAG 2.5.8 (24 px).
- **Recomendación**: `sm` solo desde `md` (`min-h-control md:min-h-9`). *Solo presentación.*

#### UX-A11Y-02 — Gráfico de frecuencias ilegible a 360 px · **Media** · Confirmado · D + N

- **Evidencia**: [08-estadisticas-grafico-360.jpg](capturas-2026-11-30/08-estadisticas-grafico-360.jpg). Los rótulos del eje usan `font-size="9"` en unidades del `viewBox`; al escalar el SVG al ancho del teléfono quedan en **unos 7 px** ([templates/estadisticas/_grafico.html](../../templates/estadisticas/_grafico.html)).
- **Impacto**: el gráfico no se puede leer en el teléfono; la tabla con la misma información compensa (AC-7.5), así que no hay pérdida de información.
- **Recomendación**: en el teléfono, barras horizontales (46 filas legibles) o un `viewBox` distinto según el ancho, con rótulos de al menos 12 px. *Solo presentación.*

#### UX-A11Y-03 — Páginas muy largas en el teléfono · **Media** · Confirmado · D + N

- **Evidencia** (alto de página a 360 px): Administrar sorteos 13.541 px (24 sorteos), Sorteo de una extracción 10.565, Resultados 6.829, Extracción histórica 6.656 (20 filas), Estadísticas 3.642.
- **Impacto**: mucho desplazamiento y fatiga; las acciones de la página quedan lejos. Se origina en UX-TAB-01, UX-TAB-04 y UX-FIL-07, y en tarjetas apiladas que repiten cada rótulo por fila.
- **Recomendación**: tarjetas de fila más compactas (rótulo y valor en la misma línea para datos cortos, dos columnas de datos en la tarjeta), además de las correcciones de esos hallazgos. *Solo presentación.*

#### UX-A11Y-04 — El nombre accesible del logotipo no contiene su texto visible · **Baja** · Confirmado (axe, impacto *serious*) · D + N

- **Evidencia**: axe `label-content-name-mismatch` (WCAG 2.5.3) en las 158 revisiones con etiquetas WCAG 2.1 A: el enlace `a[href="/"]` muestra "Q6 QUINI_6" y se llama "QUINI_6, ir al inicio" (`nav.logotipo`). Los guiones E2E no lo detectan porque [e2e/apoyo/accesibilidad.ts:12](../../e2e/apoyo/accesibilidad.ts#L12) no incluye la etiqueta `wcag21a`.
- **Impacto**: quien usa control por voz y dice lo que ve ("Q6 QUINI_6") puede no activar el enlace. Bajo en la práctica, porque "QUINI_6" sí está incluido.
- **Recomendación**: ocultar el isotipo "Q6" del nombre (`aria-hidden`) o empezar el nombre con el texto visible; agregar `wcag21a` a la revisión de axe de los guiones E2E.

#### UX-A11Y-05 — Grilla de números de la jugada con un borde de bajo contraste · **Baja** · Pendiente · D + N

- **Evidencia**: las casillas 00–45 usan `--q-border` (#D1D5DB, 1,47:1 sobre blanco, "decorativo" según `contracts/tokens.md`), mientras los campos usan `--q-border-input` (4,83:1). El texto de cada casilla sí tiene buen contraste.
- **Impacto**: WCAG 1.4.11 se discute para controles cuyo texto ya los identifica; requiere el criterio del responsable o de la revisión con NVDA y baja visión.
- **Recomendación**: usar `border-input` en las casillas no elegidas.

#### UX-A11Y-06 — Observaciones de `web-design-guidelines` sobre el código · **Baja** · Confirmado · D + N

- **[WIG]** Sin `<meta name="theme-color">` (el tema oscuro mantiene la barra del navegador clara en el teléfono).
- **[WIG]** Títulos sin `text-wrap: balance`: a 360 px, "Sorteo N.º 3320 — sorteo / del 02/12/2026" y "Jugada del sorteo N.º / 3317" quedan con una palabra sola en la línea ([10](capturas-2026-11-30/10-resultados-360.jpg)).
- **[WIG]** El campo "Número de sorteo" de la búsqueda no tiene `autocomplete="off"` ([templates/resultados/_busqueda_form.html:7](../../templates/resultados/_busqueda_form.html#L7)); los filtros de administración sí lo tienen.
- **[WIG]** `outline-none` en el contenido de `Dialog` ([frontend/src/components/ui/dialog.tsx:67](../../frontend/src/components/ui/dialog.tsx#L67)). Radix lleva el foco a "Cancelar", así que no se pierde el foco visible, pero conviene verificarlo con teclado (pendiente T233).
- **[WIG]** Sin `touch-action: manipulation` (demora del doble toque en algunos navegadores móviles).
- Sin incidencias en: imágenes sin `alt`, botones de solo icono sin nombre (el ⋮ tiene `aria-label`), `transition: all`, `user-scalable=no`, `onPaste` bloqueado, "..." en lugar de "…" y `autofocus` injustificado (solo en "Cancelar" de las confirmaciones, como pide el contrato).

---

### 4.7 Contenido y lenguaje

#### UX-TXT-01 — Plurales incorrectos · **Media** · Confirmado · D + N

- **Evidencia**: "**1 aciertos**" y "1 aciertos — Sin premio" ([18](capturas-2026-11-30/18-detalle-jugada-1280.jpg); clave `comp.aciertos_sin_premio` y [templates/jugadas/_comparacion.html:33](../../templates/jugadas/_comparacion.html#L33)); "Se eliminan **1 jugadas** de usuarios" ([12a](capturas-2026-11-30/12a-eliminar-sorteo-django-1280.jpg)); "El período incluye **1 sorteos** sin información" (`est.huecos`, [07](capturas-2026-11-30/07-estadisticas-formulario-1280.jpg)).
- **Impacto**: errores visibles en las pantallas de resultados personales y en una confirmación destructiva; restan confianza en una aplicación cuya promesa es la exactitud.
- **Recomendación**: claves con singular y plural en `dominio/mensajes.py` y en `lib/mensajes.ts`. *Textos del catálogo* (el contrato de mensajes exige aprobación).

#### UX-TXT-02 — Voseo en formularios de administración · **Baja** · Confirmado · D + N

- **Evidencia**: "Dejá vacío un dato…", "Lo que guardes…", "…hasta que publiques la corrección" ([dominio/mensajes.py:582-590](../../dominio/mensajes.py#L582-L590)). [003] D-01 fija la forma neutra; `CLAUDE.md` pide catalogar los rótulos migrados "sin cambiar la redacción".
- **Recomendación**: que el responsable decida si se neutralizan (por ejemplo, "Un dato vacío se registra como no disponible").

#### UX-TXT-03 — Nombres de acciones que cambian en el recorrido · **Baja** · Confirmado · D + N

- **Evidencia**: botón "Extraer sorteo" → página "Extracción histórica de sorteos" → ruta "Extraer sorteo" → volver "Extracción histórica"; botón "Cargar sorteo" → página "Cargar sorteo" con "Cargar a mano" → página titulada "Cargar sorteo"; "Sorteos" o "Volver a sorteos" para el mismo destino; "filtro" para una búsqueda.
- **Impacto**: según `frontend-design`, una acción conserva su nombre en todo el recorrido; aquí la persona tiene que inferir que son lo mismo.
- **Recomendación**: un nombre por destino, el mismo en el botón, la ruta, el título y el enlace "Volver" (por ejemplo, "Extracción histórica" en todos). *Textos del catálogo.*

#### UX-TXT-04 — Ejemplos y unidades inconsistentes · **Baja** · Confirmado · D + N

- **Evidencia**: "Por ejemplo, 1500,50" (costo de la jugada) frente a "por ejemplo, 1.500,50" (premios); "5 MB" y "50 MB" en el selector de archivos, cuando los límites son MiB binarios (`CLAUDE.md` [004]).
- **Recomendación**: un solo ejemplo de importe (con separador de miles, como el formato es-AR de `contracts/formatos.md`); decidir si la interfaz dice "MB" (simplificación aceptada) y dejarlo registrado.

#### UX-TXT-05 — Información repetida o que parece contradecirse · **Baja** · Pendiente · D + N

- **Evidencia**: en cada modalidad del detalle de jugada, "1 aciertos" en negrita y otra vez en la insignia "1 aciertos — Sin premio" ([18](capturas-2026-11-30/18-detalle-jugada-1280.jpg)); "En curso" dos veces en la extracción en curso; en el detalle de extracción, insignia "Con error" + aviso **informativo** "Extracción finalizada con advertencias que requieren revisión" ([19](capturas-2026-11-30/19-detalle-extraccion-1280.jpg)). Esto último puede deberse a los datos de prueba; falta verificarlo con una extracción real.
- **Recomendación**: un dato, un lugar; la variante del aviso acorde a la severidad del estado.

---

### 4.8 Paridad Django ↔ Next.js

#### UX-PAR-01 — Next.js: la 404 de un sorteo inexistente sale en blanco · **Alta** · Pendiente · N

- **Evidencia**: [22-next-404-sorteo-inexistente-1280.jpg](capturas-2026-11-30/22-next-404-sorteo-inexistente-1280.jpg). `GET /resultados/1/` responde 404 con el título "Página inexistente · QUINI_6", pero el `<body>` queda vacío (`document.body.innerText.length = 0`) y axe informa `html-has-lang` sobre `#__next_error__` (documento de error de reserva). La 404 genérica (`/no-hay-tal/`) sí se dibuja con su `h1`.
- **Impacto**: si se reproduce en la compilación de producción, quien siga un enlace viejo a un sorteo verá una página en blanco al conmutar Resultados.
- **Verificación necesaria**: `next build && next start` (o el entorno de pruebas con Caddy) y el guion E2E de la 404 con `E2E_RUTAS_NEXT`.

#### UX-PAR-02 — Next.js: el panel del sorteo no muestra "corrección en preparación" · **Media** · Confirmado (dibujo del servidor) · N

- **Evidencia**: en el sorteo 2953, Django muestra "Números: Publicado · corrección en preparación"; Next.js, solo "Números: Publicado" (encabezados medidos).
- **Impacto**: la persona administradora no ve en el encabezado del bloque que hay una corrección pendiente (sí la ve más abajo).
- **Recomendación**: agregar la insignia en [frontend/src/app/administracion/concursos/[numero]/[modalidad]/_bloque.tsx](../../frontend/src/app/administracion/concursos/[numero]/[modalidad]/_bloque.tsx) y cubrirla en el guion E2E compartido.

#### UX-PAR-03 — Next.js antes de hidratar: campo de fecha con dos calendarios y sin "Agregar" · **Media** · Pendiente · N

- **Evidencia**: [23-next-fecha-sin-hidratar-1280.jpg](capturas-2026-11-30/23-next-fecha-sin-hidratar-1280.jpg). El `<input type="date">` nativo (con su propio icono) se dibuja junto al botón "Abrir calendario"; en Django ese botón es `solo-con-scripts`. En "Registrar jugada", Next.js no dibuja "Agregar" (Django sí, con scripts).
- **Verificación necesaria**: repetir con la compilación de producción y con scripts desactivados (proyecto `sin-scripts` de Playwright) para separar el defecto real de la limitación de `next dev` (§ 2.8).

---

### 4.9 Sistema de diseño y documentación

#### UX-SIS-01 — No existen patrones de pantalla documentados · **Media** · Confirmado

- **Evidencia**: `ui/patrones.md` no existe (`CLAUDE.md` § Diseño lo anuncia para la feature "Sistema de diseño y patrones de pantalla"). `contracts/componentes.md` define componentes, pero no su composición.
- **Impacto**: es la causa raíz de UX-FIL-01, UX-ACC-04 y UX-NAV-04. Cada feature compuso sus pantallas sin una referencia común.
- **Recomendación**: crear `ui/patrones.md` con los cinco patrones de § 6 antes de modificar pantallas (Constitución X, `CLAUDE.md` § Diseño).

#### UX-SIS-02 — Storybook desactualizado e incompleto · **Media** · Confirmado · N

- **Evidencia**: `frontend/storybook-static/` es del 22/11, con 16 componentes y 49 historias; las fuentes tienen 25 archivos de historias. Faltan en la compilación todos los de [004] (`FiltrosSorteos`, `InsigniaRevision`, `RutaNavegacion`, `TarjetaOpcion`, `PanelOrigen`, `ResumenArchivo`, `ResumenLote`, `SelectorArchivos`, `ComparacionValores`). Faltan historias de `NavBar`, `AccountMenu`, `ThemeSelect`, `Toast`, `Skeleton` y `BotonEnviar`, y estados del contrato (Button: `enlace`, foco y pulsado; DataTable: cargando y filtrada). La historia `ConfirmDialog` dibuja "Cancelar" como enlace, distinto de la pantalla real.
- **Impacto**: Storybook no sirve hoy como referencia visual para decidir patrones.
- **Recomendación**: regenerar la compilación y completar los estados que exige `contracts/componentes.md` § 3 ("con todos sus estados").

#### UX-SIS-03 — Estilos en línea, token inexistente y textos literales en plantillas · **Baja** · Confirmado · D

- **Evidencia**: estilos en línea que contradicen las clases del mismo elemento: `max-w-xl` + `style="max-width:none"` ([templates/resultados/admin/premios.html:11](../../templates/resultados/admin/premios.html#L11)), `justify-between` + `justify-content:flex-start` (numeros.html:14), `items-center` + `align-items:flex-start` (_busqueda_form.html:3). Además, `var(--espacio-3)` (UX-FOR-06). Las plantillas de [001] tienen textos literales ("Ver premios y detalle", "Premios", "Fuente:", "Marcar como Observado"…) pese a la regla [003] "Ningún texto visible literal" (secundario: no es visual, pero impide corregir textos en un solo lugar).
- **Recomendación**: eliminarlos al aplicar los patrones; catalogar los textos restantes.

#### UX-SIS-04 — Ritmo vertical: márgenes de encabezado dentro de tarjetas y pie no anclado · **Baja** · Confirmado · D + N

- **Evidencia**: los `h2`/`h3` conservan `margin-top` de la capa base dentro de tarjetas con relleno: el espacio superior de las tarjetas es unas 2,5 veces el inferior (Últimos resultados, Detalle de sorteo, Panel; [24](capturas-2026-11-30/24-detalle-sorteo-1280.jpg)). En páginas cortas, queda una franja de fondo debajo del pie ([20](capturas-2026-11-30/20-historial-vacio-1280.jpg), [21](capturas-2026-11-30/21-administracion-inicio-1280.jpg)).
- **Recomendación**: `:first-child { margin-top: 0 }` en tarjetas (o espaciado con `gap`); `body` como columna flexible con `main` que crece. *Solo presentación.*

#### UX-SIS-05 — Estados vacíos con dos tratamientos · **Baja** · Confirmado · D + N

- **Evidencia**: `EmptyState` completo en Mis jugadas, Cargas, Permisos y búsqueda; tarjeta con texto suelto en el Historial del sorteo ([20](capturas-2026-11-30/20-historial-vacio-1280.jpg)) y en "no tiene modalidades aplicables". El título del vacío es `h2` dentro de una sección que ya tiene `h2` (Cargas, Permisos). El icono `list-ordered` se usa para cargas y permisos, que no son listas numeradas.
- **Recomendación**: `EmptyState` en todos los casos, con el nivel de encabezado según su contexto e iconos acordes.

#### UX-SIS-06 — Tipografía del sistema sin decisión · **Baja** · Pendiente de decisión

- **Evidencia**: `font-family` medido: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto…` (Segoe UI en Windows, Roboto en Android). `CLAUDE.md` [003] lo deja pendiente para la feature de diseño; `frontend-design` desaconseja Roboto y Arial como elección deliberada.
- **Recomendación**: § 9.4.

---

### 4.10 Aspectos que funcionan bien (para conservar)

- **Tokens y temas**: contraste medido y probado (`ui/tokens.test.ts`); el tema oscuro mantiene el significado de cada color; axe sin incidencias de contraste en ninguno de los dos temas.
- **Sin desplazamiento horizontal** en las 400 capturas, incluidas tablas de 6 columnas a 360 px.
- **Tablas apilables** con rótulo por dato a 360 px, y menú ⋮ anclado dentro de la pantalla.
- **Formularios de cuenta** (Ingresar, Crear cuenta): una columna, etiquetas claras, "Mostrar" contraseña con texto, botón a todo el ancho.
- **Estado vacío de Mis jugadas**: icono, título, explicación y una acción concreta ("Registrar mi primera jugada").
- **Confirmación de eliminar sorteo**: explica qué se pierde, distingue niveles de riesgo y pide escribir el número (Constitución IX).
- **Comparación de jugada**: tarjetas por modalidad con aciertos resaltados (verde + subrayado + borde, no solo color).
- **Paridad**: el mismo marcado en Django y Next.js permitió comparar las capturas una a una; la estrategia de [003] funciona.

---

## 5. Comparación de consistencia

### 5.1 Problemas que se repiten entre pantallas

| Problema | Pantallas | Hallazgos |
|----------|-----------|-----------|
| Encabezado de página sin estructura fija (título, estado, acciones) | Detalle de sorteo (estado a la derecha), Panel (estado + 3 acciones en la misma fila), Mis jugadas (acción a la derecha), Administrar sorteos (acciones debajo), Extracción (estado debajo) | ACC-02, NAV-03 |
| Acción principal sin regla | Administrar sorteos, Resultados, Panel, formularios en el teléfono | ACC-01, ACC-03 |
| Filtros | Administrar sorteos, Extracción histórica, Estadísticas, Búsqueda | FIL-01 a FIL-06 |
| Confirmaciones | 5 pantallas, 5 composiciones | ACC-04, FOR-05 |
| Volver | Presente o ausente; destino y texto variables | NAV-04 |
| Insignias | `.estado` / `insignia` / texto en negrita | TAB-03 |
| Tablas | DataTable frente a tablas propias | TAB-02, TAB-04 |
| Vacíos | EmptyState frente a texto suelto | SIS-05 |

### 5.2 Componentes que deberían compartir un patrón

- **Encabezado de página** (`PageHeader`, nuevo): ruta + volver + `h1` + insignia de estado + acciones de página. Hoy cada plantilla lo arma a mano.
- **Barra de filtros** (`FiltrosSorteos` generalizado): Administrar sorteos y Extracción histórica.
- **Barra de resultados** (nueva): total + filtros activos + acción masiva.
- **Confirmación** (`ConfirmDialog` / página): las cinco confirmaciones.
- **Lista de datos** (`dl.datos`): resúmenes de Extracción, Detalle de jugada, Eliminar sorteo (hoy cada uno con su propia composición).

### 5.3 Diferencias entre Django y Next.js

| Diferencia | Tipo | Hallazgo |
|------------|------|----------|
| 404 de un sorteo inexistente en blanco en Next.js | Pendiente (alta) | PAR-01 |
| Ruta de navegación vacía en "Eliminar sorteo" (Django) | Confirmado | NAV-02 |
| "corrección en preparación" ausente en el panel de Next.js | Confirmado | PAR-02 |
| DateField y "Agregar" antes de hidratar | Pendiente | PAR-03 |
| Todo lo demás (34 de 40 estados): mismo alto, encabezados y botones | — | — |

Ninguna recomendación de este informe propone retirar plantillas de Django ni componentes necesarios para la convivencia: cada cambio de presentación debe hacerse **en las dos implementaciones** (o en `ui/`, que es común) mientras dure la Etapa 3.

---

## 6. Evaluación de patrones

### 6.1 Patrones existentes

| Patrón (implícito) | Estado | Dónde se aplica bien | Dónde no |
|--------------------|--------|----------------------|----------|
| Estructura global (encabezado, `main` de 72 rem, pie con tema) | Consistente | Todas las pantallas | — |
| Formulario de una columna en tarjeta (28–36 rem) | Bastante consistente | Ingresar, Crear cuenta, Registrar jugada, Modificar, Cargar a mano, Otorgar permiso | Premios (ancho completo, roto), Extracción (sin tarjeta) |
| DataTable apilable | Consistente en su núcleo | Resultados, Mis jugadas, Sorteos, Extracciones, Permisos, Cargas | Detalle de extracción, Sorteo de una extracción, Estadísticas (tablas propias) |
| ActionMenu ⋮ | Consistente | Sorteos, Extracciones, Permisos | — |
| EmptyState | Mayormente consistente | Mis jugadas, Búsqueda, Cargas, Permisos | Historial, "sin modalidades" |
| RutaNavegacion + BackLink | Parcial | Sorteos y sus pantallas hijas | Cargas, Permisos (sin BackLink), Eliminar sorteo (Django) |
| Filtros | **Inconsistente** | — | Cuatro variantes |
| Confirmación | **Inconsistente** | — | Cinco variantes |
| Encabezado de página | **Inexistente como patrón** | — | Cada pantalla distinta |

### 6.2 Patrones que conviene formalizar en `ui/patrones.md`

1. **Listado con filtros** (Administrar sorteos, Extracción histórica, Cargas, Permisos; con adaptación, Resultados):
   `PageHeader` (título + acción principal) → filtros (tarjeta; plegada en el teléfono con "Filtros (n)"; agrupados por concepto; rangos en `fieldset`; "Aplicar" `secundario` al pie y "Quitar filtros" `fantasma`) → **barra de resultados** (total en `role="status"` + chips de filtros activos + acción masiva) → DataTable → Pagination numerada. Sin envío automático.
2. **Detalle**: `PageHeader` (ruta, volver, `h1` = nombre de la entidad, insignia de estado, acciones de página a la derecha o ⋮) → resumen en `dl.datos` → secciones con `h2` y separador (no tarjetas anidadas) → acciones de cada sección al pie de la sección, con el paso siguiente como principal.
3. **Formulario**: una columna (28–36 rem) en tarjeta; tablas de captura (premios) a ancho completo con columnas reales; campos agrupados en `fieldset`; ayudas debajo de la etiqueta; errores con icono junto al campo y resumen arriba (FR-033); acciones al pie: principal a la derecha en escritorio (a todo el ancho en el teléfono), "Cancelar" `secundario`.
4. **Estado vacío**: siempre `EmptyState`; título con el nivel de encabezado que corresponda; "sin datos" con acción solo si el perfil la tiene; "sin coincidencias" con el texto propio del filtro o la búsqueda.
5. **Confirmación**: misma composición como página (sin scripts) y como diálogo: tarjeta centrada de 32 rem; `h1` (o título del diálogo) en forma de pregunta con el nombre de la entidad; datos de la entidad en `dl`; aviso de consecuencias (`danger` si es irreversible); campo de confirmación si corresponde; "Cancelar" (`secundario`, foco inicial) a la izquierda y la acción (`destructivo` con icono, o `principal`) a la derecha; BackLink arriba.

### 6.3 Pantallas que necesitan una composición propia

- **Resultados (inicio público)**: es una portada de consulta, no un listado. El protagonista debería ser el último sorteo (bolillas grandes por modalidad); la búsqueda, compacta debajo; el historial, paginado.
- **Estadísticas**: consulta con gráfico; los filtros son parámetros de la consulta, no un acotamiento de listado. Toma del patrón de filtros solo la ubicación y el botón explícito.
- **Panel del sorteo**: es un espacio de trabajo por bloques; necesita el patrón Detalle con una "lista de tareas" por modalidad.
- **Ingresar / Crear cuenta**: formulario centrado, correcto tal como está.

---

## 7. Evaluación responsive y accesibilidad

### 7.1 Por viewport

| Viewport | Observaciones |
|----------|---------------|
| **360 px** | Sin desplazamiento horizontal. Páginas muy largas (A11Y-03). Botones principales que no ocupan el ancho (ACC-03). Objetivos de 36 px (A11Y-01). Gráfico ilegible (A11Y-02). Títulos `h2` partidos con una palabra sola. Menú "Menú" correcto. |
| **768 px** | **Navegación y celdas con palabras partidas** (NAV-01). Tablas en modo escritorio con 5–6 columnas muy apretadas; "Modalidad" ocupa la mitad del ancho. La rejilla de filtros en 2 columnas separa los rangos. |
| **1280 px** | Formulario de premios roto (FOR-01). Desalineación de cifras (TAB-02). Tablas de 3 columnas estiradas a 1.200 px (TAB-05). Panel con el encabezado saturado (ACC-02). |
| **Tema oscuro (360 y 1280)** | Coherente; axe sin incidencias de contraste; las insignias conservan su significado. No se encontraron problemas propios del tema oscuro. |

### 7.2 Resultados de axe

| Regla | Impacto | Dónde | Hallazgo |
|-------|---------|-------|----------|
| `label-content-name-mismatch` | serious | Logotipo, todas las pantallas (D + N) | A11Y-04 |
| `html-has-lang` | serious | 404 de sorteo inexistente (N) | PAR-01 |
| `color-contrast` (tema oscuro) | — | Sin incidencias | — |
| Resto de las reglas WCAG 2.0/2.1/2.2 A y AA | — | Sin incidencias | — |

### 7.3 Teclado y lector de pantalla

No se recorrieron manualmente (§ 2.8). Por código: foco visible global (`:focus-visible`, 2 px + 2 px), "Saltar al contenido", `aria-current` en la navegación y en la ruta, errores con `aria-describedby` y `aria-invalid`, ⋮ con nombre accesible. Riesgos para verificar con NVDA (T145/T233): el envío automático del filtro de extracciones (FIL-04), los `<details>` sin estilo del panel (FOR-03) y los dos "Buscar" con el mismo nombre (FIL-06).

### 7.4 Resumen de `web-design-guidelines`

| Grupo de reglas | Resultado |
|-----------------|-----------|
| Accesibilidad (etiquetas, nombres, semántica, encabezados) | Bien en general; falla en encabezados (NAV-03), nombre del logotipo (A11Y-04) y botones con el mismo nombre (FIL-06) |
| Estados de foco | Bien; verificar `Dialog` (A11Y-06) |
| Formularios | Etiquetas y errores bien; falta `autocomplete` en la búsqueda; ejemplos de formato inconsistentes (TXT-04) |
| Animación | Bien: `prefers-reduced-motion` respetado, transiciones con propiedades explícitas |
| Tipografía | `tabular-nums` presente; falta `text-wrap: balance` en títulos; "…" usado correctamente |
| Manejo de contenido | **Falla**: `overflow-wrap: anywhere` global (NAV-01); insignias que se parten (TAB-03) |
| Navegación y estado | Bien: filtros, orden y página en la dirección |
| Interacción táctil | Objetivos de 36 px (A11Y-01); sin `touch-action` |
| Tema oscuro | `color-scheme` correcto; sin `theme-color` |
| Locale | Formatos es-AR centralizados (`fecha_ar`, `pesos`, `lib/formato.ts`) |
| Textos | Voz activa y verbos al inicio en general; plurales y vocabulario (TXT-01, TXT-03) |

---

## 8. Recomendaciones priorizadas

### Prioridad 1 — Afectan significativamente la experiencia

| # | Recomendación | Pantallas | Resuelve | Tipo de cambio |
|--:|---------------|-----------|----------|----------------|
| 1 | Corregir la tabla del formulario de premios y agregar una comprobación visual en E2E | Premios | FOR-01 | Presentación |
| 2 | Quitar `overflow-wrap: anywhere` global y evitar el corte de la navegación en 768–880 px | Todas | NAV-01 | Presentación |
| 3 | Dar a Estadísticas un botón propio para aplicar modalidad y período | Estadísticas | FIL-02 | Presentación |
| 4 | Resumen compacto de la columna "Modalidad" y "Sin cargar" en neutral | Administrar sorteos | TAB-01, A11Y-03 | Presentación (aprobar en spec: cambia lo visible en la fila) |
| 5 | Verificar la 404 de Next.js en compilación de producción y corregirla si se reproduce | Detalle de sorteo (N) | PAR-01 | Corrección |
| 6 | Corregir la ruta de navegación de "Eliminar sorteo" en Django | Eliminar sorteo | NAV-02 | Presentación |
| 7 | Corregir los plurales | Detalle de jugada, Eliminar sorteo, Estadísticas | TXT-01 | Textos del catálogo (aprobación) |

### Prioridad 2 — Inconsistencias visuales importantes

| # | Recomendación | Pantallas | Resuelve | Tipo de cambio |
|--:|---------------|-----------|----------|----------------|
| 8 | Escribir `ui/patrones.md` con los cinco patrones de § 6.2 y `PageHeader` | Todas | SIS-01 | Documentación (aprobación, Const. X) |
| 9 | Aplicar el patrón "Listado con filtros" (agrupación de rangos, chips, barra de resultados, sin envío automático) | Sorteos, Extracciones | FIL-01, FIL-03, FIL-04, FIL-05 | Presentación (chips: línea de spec) |
| 10 | Resolver la regla de botón principal (conflicto RN-11 ↔ [004] AC-3.2) y aplicarla, con ancho completo en el teléfono | Sorteos, Resultados, formularios | ACC-01, ACC-03 | Presentación + **decisión del responsable** |
| 11 | Unificar las confirmaciones | 5 confirmaciones | ACC-04, FOR-05 | Presentación |
| 12 | Rediseñar el encabezado y las acciones del panel del sorteo | Panel | ACC-02, FOR-03 | Presentación |
| 13 | Un solo `StatusBadge`; separar "cifras" de "alinear a la derecha" | Todas las tablas | TAB-02, TAB-03 | Presentación |
| 14 | Títulos y "Volver" según la ruta; vocabulario por destino | Administración | NAV-03, NAV-04, TXT-03 | Presentación + textos |
| 15 | Unificar la búsqueda pública | Resultados, Buscar | FIL-06 | Presentación + textos |
| 16 | Llevar `sm` solo a escritorio | Estadísticas, Extracción, cuenta | A11Y-01 | Presentación |
| 17 | Regenerar Storybook y completar estados | Componentes | SIS-02 | Documentación |
| 18 | Agregar la insignia de corrección en el panel de Next.js | Panel (N) | PAR-02 | Paridad |

### Prioridad 3 — Refinamiento y calidad visual

| # | Recomendación | Resuelve | Tipo de cambio |
|--:|---------------|----------|----------------|
| 19 | Formulario de números en rejilla de 6 | FOR-02 | Presentación |
| 20 | Estilo del selector de archivos | FOR-04 | Presentación |
| 21 | Gráfico legible en el teléfono | A11Y-02 | Presentación |
| 22 | Tablas propias de extracción como DataTable y `dl` | TAB-04 | Presentación |
| 23 | Ritmo vertical en tarjetas y pie anclado | SIS-04, FOR-06 | Presentación |
| 24 | EmptyState en todos los vacíos | SIS-05 | Presentación |
| 25 | Una sola paginación numerada | FIL-08 | Presentación (aprobación) |
| 26 | Paginación del listado público | FIL-07 | **Funcional** (spec) |
| 27 | Datos de estado en la entrada de Administración | ACC-05 | **Funcional** (spec) |
| 28 | Nombre del logotipo y `wcag21a` en E2E; `theme-color`, `text-wrap: balance`, `autocomplete`, `touch-action` | A11Y-04, A11Y-06 | Presentación + prueba |
| 29 | Eliminar estilos en línea y catalogar textos literales | SIS-03 | Mantenimiento |
| 30 | Voseo, ejemplos de importe y unidades | TXT-02, TXT-04 | Textos (decisión) |
| 31 | Tabla de frecuencias más compacta | TAB-05 | Presentación |
| 32 | Una sola regla para las acciones por fila | TAB-06 | Presentación |

---

## 9. Propuesta de dirección visual

Coherente con `ui/tokens.css`, RN-11 y RN-12: **no cambia la paleta ni el sistema**, sino cómo se componen las pantallas. El sujeto es un juego con números de dos cifras, extractos oficiales y fechas; quienes lo usan son personas que consultan rápido desde el teléfono y administradores que procesan cientos de sorteos en escritorio. Una aplicación de datos clara, no una landing.

### 9.1 Identidad visual

- **La bolilla es el elemento memorable.** Es lo único propio del dominio y ya existe (`.bolilla`). Vale la pena darle protagonismo donde importa (últimos resultados, comparación de jugada) y no repetirla como decoración. Todo lo demás, sobrio y disciplinado: "gastar la audacia en un solo lugar" (`frontend-design`).
- Mantener el azul `#1E40AF` como color de acción y navegación, y el naranja de acento **solo** para el número consultado o una cifra destacada (como ya hace el gráfico).
- Evitar el "kit de tarjetas" genérico: no todo necesita una tarjeta con sombra. Tarjetas para entidades (un sorteo, una jugada, un formulario); secciones con separador para las partes de un detalle.

### 9.2 Jerarquía

- Tres niveles de texto por pantalla: `h1` (2 rem, el nombre de lo que se ve), `h2` de sección (1,5 rem) y datos (1 rem, rótulos en `muted-foreground` de 14 px). Hoy hay `h2` de 24 px dentro de tarjetas que compiten con el `h1`.
- **Un paso siguiente visible**: en cada pantalla, como mucho un botón principal; en el panel del sorteo, el principal se mueve al bloque que está listo para avanzar.
- El estado de la entidad (insignia) siempre al lado del título, nunca dentro de una línea de metadatos.

### 9.3 Distribución

- **Encabezado de página fijo**: ruta (escritorio) → volver → título + estado → acciones de página alineadas a la derecha (en el teléfono, debajo y a todo el ancho).
- Escritorio de administración: aprovechar el ancho de 72 rem con **tablas densas** (filas de 44–52 px), no con tarjetas altas. Público: columnas de lectura más angostas (≈ 48 rem) para resultados y estadísticas, con la tabla de frecuencias en dos columnas.
- Teléfono: una columna; tarjetas de fila compactas (rótulo y valor en la misma línea cuando el dato es corto).

### 9.4 Color y tipografía

- **Color**: sin cambios de tokens. Regla de uso: el ámbar (`warning`) solo para lo que pide atención; "Sin cargar", "Sin pendientes" y similares en `neutral`; verde solo para "publicado / con premio"; rojo solo para error o acción destructiva. Así, una página "sana" se ve tranquila y lo que pide trabajo resalta.
- **Tipografía** (decisión pendiente del responsable, `CLAUDE.md` [003]): la pila del sistema da Segoe UI en Windows y Roboto en Android, sin un carácter propio. Para una aplicación de datos con muchas cifras conviene **una sola familia sans con cifras tabulares bien diseñadas** y buen rendimiento en tamaños pequeños, autoalojada para respetar el presupuesto de JS y la política sin terceros. Dos rumbos a evaluar con una prueba visual: (a) una grotesca humanista sobria para texto y cifras, o (b) mantener la del sistema y dar identidad solo con las bolillas (costo cero). Se recomienda decidirlo en la feature de diseño con capturas de las bolillas, una tabla de premios y la navegación en ambas opciones.
- Escala ya definida (12/14/16/18/24/32); aplicar `text-wrap: balance` a los títulos.

### 9.5 Espaciado

- Escala de 4 px ya vigente. Reglas de composición: 24 px entre secciones, 16 px dentro de una tarjeta, 8 px entre rótulo y control; sin `margin-top` en el primer hijo de una tarjeta; `gap` en lugar de márgenes sueltos.

### 9.6 Organización de filtros y acciones

- **Filtros**: siempre entre el encabezado de página y el listado; agrupados por concepto (qué sorteo, cuándo, en qué situación); rangos juntos; aplicar con un botón explícito; filtros activos como **chips** en la barra de resultados, junto al total, cada uno con su "quitar"; "Quitar filtros" al final de los chips.
- **Acciones**: de página → en el encabezado; de selección o masivas → en la barra de resultados, con el alcance en el texto ("Publicar los 12 sorteos filtrados"); por fila → la fila abre el detalle, y el ⋮ solo agrupa acciones que no son "ver".

### 9.7 Patrones de componentes

Componentes nuevos a proponer en la feature de diseño (con su versión en Django y en React, mismo marcado): `PageHeader`, `BarraResultados` (total + chips + acción masiva), `ChipFiltro`, `ListaDatos` (`dl` estilizado). Componentes a consolidar: `StatusBadge` (absorbe `.estado`), `ConfirmDialog` (composición única), `FiltrosSorteos` (generalizado como `Filtros`), `Pagination` (una sola variante).

---

## 10. Pendientes y limitaciones

| Pendiente | Qué se necesita |
|-----------|-----------------|
| Next.js con scripts (hidratación), PAR-01 y PAR-03 | Compilación de producción (`next build && next start`) o el entorno de pruebas con Caddy (quickstart de [003] § 2) y los guiones E2E con `E2E_RUTAS_NEXT` |
| Enrutador Caddy (`QUINI6_RUTAS_NEXT`, `X-Interfaz`, vuelta automática) | `docker compose up -d proxy` con las rutas en prueba |
| Paginación numerada de Administrar sorteos con datos reales | Base con más de 50 sorteos (la de [004] T132 con los sorteos 3100–3219, `preparar_e2e` actualizado) |
| Detalle de una carga, publicación en lote (confirmación, avance, resumen), "Volver al formulario" | Recorrerlas en un entorno descartable (requieren POST) |
| Editar jugada y Eliminar jugada | Una jugada de prueba en un sorteo sin resultados |
| Teclado, NVDA y control por voz (menús ⋮, calendario, diálogos, toasts, FIL-04, FOR-03) | T145 y T233 del responsable |
| A11Y-05 (borde de la grilla de números) y TXT-05 (estado de la extracción) | Criterio del responsable; una extracción real |
| Storybook de [004] | Regenerar `storybook-static` (`npm run storybook:build -w frontend`) |
| Tema oscuro a 768 px | Repetir la pasada con ese ancho |
| Navegadores distintos de Chromium (Safari iOS, Firefox) | Pruebas manuales en dispositivos |

---

## 11. Conclusión

**Abordar primero** (en este orden):

1. **UX-FOR-01** (formulario de premios): es el único defecto crítico y afecta la exactitud de los datos publicados. Corrección acotada en `ui/dominio.css` y en las dos plantillas.
2. **UX-NAV-01, UX-NAV-02, UX-TXT-01**: correcciones pequeñas con efecto visible en muchas pantallas.
3. **Verificar UX-PAR-01** antes de conmutar Resultados a Next.js en la Etapa 3.
4. **Escribir `ui/patrones.md`** y, con ese documento aprobado, abrir la feature "Sistema de diseño y patrones de pantalla" que aplique los patrones de Listado con filtros, Detalle, Formulario, Estado vacío y Confirmación (UX-FIL-*, UX-ACC-*, UX-TAB-01).

**Decisiones que necesitan aprobación del responsable:**

| Decisión | Contexto |
|----------|----------|
| Regla de botón principal frente a [004] AC-3.2 ("Extraer" y "Cargar" con la misma variante) | UX-ACC-01 |
| Presentación compacta de la columna "Modalidad" | UX-TAB-01 (AC-7.1 exige conservar la columna) |
| Chips de filtros activos que se quitan de a uno | UX-FIL-03 / FIL-05 |
| Paginación del listado público y estado en la entrada de Administración | UX-FIL-07, UX-ACC-05 (cambios funcionales: requieren spec) |
| Una sola variante de paginación | UX-FIL-08 |
| Neutralizar el voseo de los rótulos migrados | UX-TXT-02 |
| Tipografía | UX-SIS-06, § 9.4 |
| Textos nuevos o corregidos del catálogo (plurales, títulos, vocabulario) | UX-TXT-01, UX-TXT-03, UX-NAV-03 (contrato de mensajes) |
| Ruta de navegación en el teléfono | UX-NAV-05 |

Este informe no modifica código, estilos, tokens, componentes, especificaciones, historias ni datos. Las únicas incorporaciones al repositorio son este archivo y la carpeta [`capturas-2026-11-30/`](capturas-2026-11-30/).

### Anexo — Índice de capturas de evidencia

| Archivo | Muestra |
|---------|---------|
| `01-premios-tabla-rota-1280.jpg` | FOR-01 |
| `02-navegacion-palabras-partidas-768.jpg` | NAV-01, FIL-03 |
| `03-listado-sorteos-filtrado-1280.jpg` | FIL-01, FIL-03, FIL-05, TAB-01, ACC-01 |
| `04-listado-sorteos-360.jpg` | TAB-01, A11Y-03 |
| `05-filtros-sorteos-error-360.jpg` | FIL-03, ACC-03 |
| `06-filtro-extracciones-1280.jpg` | FIL-01, FIL-04 |
| `07-estadisticas-formulario-1280.jpg` | FIL-02, TAB-05, TXT-01 |
| `08-estadisticas-grafico-360.jpg` | A11Y-02 |
| `09-resultados-1280.jpg` | FIL-06, TAB-02 |
| `10-resultados-360.jpg` | FIL-07, A11Y-06 |
| `11-panel-sorteo-1280.jpg` | ACC-02, FOR-03, TAB-03, NAV-05 |
| `12a-eliminar-sorteo-django-1280.jpg` / `12b-…-next-1280.jpg` | NAV-02, ACC-04, TXT-01 |
| `13a`, `13b`, `13c` | ACC-04, FOR-05 |
| `14-formulario-numeros-1280.jpg` | FOR-02 |
| `15-cargar-sorteo-1280.jpg` | FOR-04, NAV-04 |
| `16-mis-jugadas-360.jpg` / `17-mis-jugadas-1280.jpg` | ACC-03, TAB-02, TAB-03 |
| `18-detalle-jugada-1280.jpg` | TXT-01, TXT-05 |
| `19-detalle-extraccion-1280.jpg` | NAV-03, TAB-04, TXT-05 |
| `20-historial-vacio-1280.jpg` | SIS-05, SIS-04 |
| `21-administracion-inicio-1280.jpg` | ACC-05, SIS-04 |
| `22-next-404-sorteo-inexistente-1280.jpg` | PAR-01 |
| `23-next-fecha-sin-hidratar-1280.jpg` | PAR-03 |
| `24-detalle-sorteo-1280.jpg` | SIS-04 |
| `25-extraccion-sorteo-1280.jpg` | TAB-04 |
