# Presentación del documento de patrones (T036)

**Para**: el responsable del proyecto, antes de aprobar [contracts/patrones.md](../../ui/patrones.md) (T037, FR-009, Constitución X).
**Fecha**: 30/11/2026 · **Capturas "hoy"**: línea base de T003, en `e2e/capturas/2026-11-30-django/` y `e2e/capturas/2026-11-30-next/` (no versionadas; se regeneran con `npm run capturas -w e2e`). Nombre de cada archivo: `‹n›-‹estado›-‹ancho›-‹tema›.jpg`.

Cada fila muestra la pantalla de ejemplo de un patrón tal como se ve hoy y dónde está su esquema propuesto a 360 y 1280 px. Los esquemas usan la notación del documento (`[ Texto ]` secundario, `(( Texto ))` principal, `[x Texto]` filtro aplicado, `▸` plegado).

## Patrones (§ 3)

| Patrón | Pantalla de ejemplo | Hoy (360 / 1280, tema claro) | Esquema propuesto | Qué cambia a la vista |
|--------|---------------------|------------------------------|-------------------|-----------------------|
| 3.1 Listado con filtros | Administrar sorteos | `19-sorteos-360-claro.jpg` · `19-sorteos-1280-claro.jpg` (filtrado: `20-sorteos-filtrado-…`; con error: `21-sorteos-error-…`) | § 3.1 | Filtros en tres grupos con "Aplicar filtros" secundario; total con los filtros aplicados que se quitan de a uno; columna "Modalidad" en una línea; ningún botón principal; paginación numerada. Hoy mide 27.393 px a 360 y 10.975 a 1280 (meta: 12.000 y 4.000) |
| 3.2 Detalle | Detalle de extracción | `35-extraccion-…` · sorteo de una extracción: `36-extraccion-sorteo-…` | § 3.2 | `PageHeader` (ruta, "Volver" con el nombre del nivel anterior, `h1` = último nivel, insignia junto al título, acciones a la derecha); datos en lista; secciones con título y separador, sin tarjetas anidadas |
| 3.3 Formulario | Premios de una modalidad · Números | `26-premios-…` · `25-numeros-…` | § 3.3 | Acciones al pie con "Cancelar" secundario a la izquierda; principal a todo el ancho a 360 px; números en rejilla de 6 (3 + 3 a 360 px); selector de archivos con área delimitada |
| 3.4 Estado vacío | Historial vacío del sorteo | `29-historial-…` | § 3.4 | El mismo `EmptyState` en todos los vacíos (icono acorde, título, explicación, acción si el perfil la tiene) |
| 3.5 Confirmación | Eliminar sorteo · Quitar permiso | `30-eliminar-sorteo-…` · `39-quitar-permiso-…` | § 3.5 | Una sola composición para las cinco confirmaciones: tarjeta centrada, pregunta con la entidad, datos, aviso, campo si corresponde, "Cancelar" secundario con el foco inicial y la acción a la derecha (a 360 px, la acción arriba y "Cancelar" debajo, a todo el ancho) |
| 3.6 Carga | (interfaz nueva, al pasar de una pantalla a otra) | — | § 3.6 | "Cargando…" con su icono solo mientras llega la pantalla siguiente con scripts; sin esqueletos; nunca en la carga inicial ni sin scripts |

## Composiciones propias (§ 5)

| Composición | Hoy | Esquema | Qué cambia a la vista |
|-------------|-----|---------|-----------------------|
| 5.1 Resultados | `01-resultados-…` (30.107 px a 360) | § 5.1 | Último sorteo con bolillas primero; un solo bloque "Buscar un sorteo" con "Buscar por número" y "Buscar por fecha"; "Todos los sorteos" en páginas de 20 (HU-10) |
| 5.2 Estadísticas | `05-estadisticas-…` · `06-estadisticas-numero-…` | § 5.2 | "Aplicar" propio en el grupo "Período"; "Consultar" solo para el número; tabla de frecuencias de 32 rem; gráfico horizontal legible a 360 px |
| 5.3 Panel del sorteo | `23-panel-publicado-…` · `24-panel-borrador-…` | § 5.3 | Cada modalidad como sección; cada bloque como fila; el paso siguiente es principal solo en el bloque listo; los disparadores de motivo como botones secundarios |
| 5.4 Entrada de Administración | `18-administracion-…` | § 5.4 | Dos tarjetas iguales con su dato de estado (HU-11) |
| 5.5 Ingresar y Crear cuenta | `07-ingresar-…` · `08-crear-cuenta-…` | § 5.5 | Sin cambios de composición (solo objetivos de 44 px, ya hechos en HU-01) |

## Decisiones que cubre la aprobación (§ 6)

Diez ya las decidió el responsable el 30/11/2026; la **5** se confirma con esta aprobación:

1. "Sin cargar" en gris; "Observado" y "En revisión" en ámbar; "Premio pendiente de determinación" en gris.
2. Extracciones con los colores de [003] RN-01 ("Finalizada" verde, "En curso" azul).
3. Dato de estado de Administración sin color.
4. Iconos nuevos `upload` y `users`; `x` también para "quitar filtro".
5. **"Ver detalle →" deja de existir**: el primer dato de la fila es el enlace al detalle (UX-TAB-06). *Pendiente: se confirma con esta aprobación.*
6. Nombres accesibles que empiezan con el texto visible ("Año: 2026, quitar filtro").
7. Al cambiar de página en "Todos los sorteos", la vista y el teclado parten del título del listado.
8. Verde para lo correcto o terminado; azul para información o un proceso en marcha; el texto ámbar nunca sobre `muted`.
9. Sección actual de la navegación: píldora `muted` con borde `border-input`.
10. "Cancelar" primero en el código y, a 360 px, debajo de la acción.
11. Filtro aplicado en píldora con ✕ al final; a 360 px la paginación muestra la primera, la actual y la última; aviso de cambios sin guardar; marcador de carga.

## Qué pasa al aprobar

- El documento pasa a `ui/patrones.md` con la fecha de aprobación (T040) y desde ese momento manda en la composición de las pantallas (`CLAUDE.md` § Diseño).
- Se habilitan las historias US3 a US8 y, en US2, los componentes que cambian lo que hoy se ve: colores de `StatusBadge` (T053), paginación numerada (T055) y tablas sin "Ver detalle →" (T057).
