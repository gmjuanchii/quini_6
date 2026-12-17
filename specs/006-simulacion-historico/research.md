# Research — Simulación de una combinación contra el histórico

**Feature**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md) · **Fecha**: 13/12/2026

Cada decisión cita los requisitos de la spec 006 que resuelve. Los IDs sin prefijo son de la spec 006; los de otras specs llevan su prefijo (`[001] RN-52`).

---

## R-01 — Una sola evaluación: la de la comparación de jugadas

- **Decisión**: la simulación llama a `dominio.comparacion.comparar_jugada(combinacion, datos)` por cada sorteo considerado y se queda con los resultados que necesita. No se escribe una segunda implementación de [001] RN-28, RN-31 y RN-49 a RN-54.
- **Fundamento**: RN-02 exige "las mismas reglas y los mismos textos" y que la simulación cambie si cambian las reglas de la comparación; con una sola función, eso se cumple por construcción. SC-002 pasa a ser una consecuencia, no un riesgo. `comparar_jugada` ya es pura (recibe `Numeros` y `DatosConcurso`) y es rápida (conjuntos de seis elementos).
- **Alternativas descartadas**: (a) un cálculo propio "solo de premios", más corto: duplica reglas y diverge con la primera corrección; (b) registrar jugadas temporales y reutilizar la vista de jugadas: viola RN-09 y [001] RN-07.

## R-02 — RN-11: se quita el corte por fecha de la comparación, no de la extracción

- **Decisión**: se eliminan las dos ramas `if concurso.fecha_sorteo < FECHA_VIGENCIA_REGLAS` de `dominio/comparacion.py` (Primer Sorteo, La Segunda, Revancha, Siempre Sale y Premio Extra). La constante `FECHA_VIGENCIA_REGLAS` **se conserva** en `dominio/tipos.py`, con su comentario actualizado, porque la usan [002] (`dominio/extraccion/normalizacion.py` y `consolidacion.py`: "Categoría de N aciertos" y el aviso "Reglas del período no verificadas", [002] RN-25) y esas reglas no cambian.
- **Fundamento**: RN-11 modifica [001] RN-33 (comparación) y nada más. [002] RN-25 describe qué informan las **fuentes** antes del 18/06/2024 y [004] RN-04 ya decide que "Categoría de N aciertos" no se carga: los sorteos cargados solo tienen las categorías del catálogo de [001] (`PRIMER`, `SEGUNDO`, `TERCER`, `UNICO`, `GANADORA`), que es justo lo que RN-11 declara aplicable a todo el histórico. Así, la simulación usa los datos tal como están, sin migración ni recarga.
- **Efecto en las jugadas**: hoy nulo (no se registran jugadas en sorteos publicados, [001] RN-07). Las pruebas de [001] AC-5.11 se reescriben como AC-2.15.
- **Alternativas descartadas**: (a) un parámetro "aplicar reglas a todo el histórico" solo para la simulación: dos comportamientos para la misma jugada y contradice RN-02; (b) borrar la constante: rompe [002] sin una spec que lo autorice.

## R-03 — Lectura de los sorteos: una consulta con solo lo publicado

- **Decisión**: nueva lectura `resultados.consultas.datos_publicados(desde, hasta) -> list[SorteoPublico]` (número, fecha, `DatosConcurso`) que:
  1. elige los concursos del período con al menos una `VersionNumeros` en estado `PUBLICADA` (FR-004; "considerado" = números publicados, no solo premios);
  2. precarga modalidades, **solo** las versiones `PUBLICADA` de números y premios, y sus categorías (cuatro consultas en total, sin importar cuántos sorteos);
  3. arma cada `DatosConcurso` con el mismo `datos_concurso()` de hoy.
- **Fundamento**: con la precarga filtrada, `estado_bloque()` devuelve `PUBLICADO`/`EN_REVISION` para lo publicado y `SIN_CARGAR` para lo demás; para la simulación, "Borrador", "Observado" y "Sin cargar" son equivalentes (no se evalúan, RN-01, AC-2.6), así que no hace falta traer las versiones en trabajo ni las reemplazadas. Nunca sale de `consultas.py` un valor no publicado (regla vigente del módulo).
- **Volumen**: ~1.300 sorteos × 5 modalidades ≈ 6.500 bloques de números, ≈ 6.500 de premios y ≈ 12.000 categorías. Es la misma escala que ya lee `premios_publicados()` para Estadísticas.
- **Alternativas descartadas**: (a) `con_versiones()` sin filtro: trae borradores y versiones reemplazadas sin necesidad (más memoria, el mismo resultado); (b) calcular aciertos en SQL: depende del motor (CLAUDE.md: sin funciones exclusivas) y duplica reglas (R-01).

## R-04 — Rendimiento: medir antes de optimizar; sin caché

- **Decisión**: la simulación se calcula entera en cada consulta (FR-011) y luego se pagina en memoria (el resumen necesita todos los resultados). Objetivo NFR-004 / SC-003: < 2 s con ~1.300 sorteos en PostgreSQL. Se agrega una prueba de rendimiento con un conjunto sintético de 1.300 sorteos completos (`tests/integration/test_006_rendimiento.py`, marcada para correr también contra PostgreSQL en el entorno paritario) con un umbral de 1,5 s para dejar margen. **Sin caché** mientras la medición cumpla.
- **Fundamento**: estimación: 4 consultas (≈ 0,3–0,6 s con ~25.000 filas) + 6.500 comparaciones puras (≈ 0,05 s). Una caché agregaría invalidación por cada publicación y corrección (RN-32 de [001]) para un problema que no está demostrado (Const. XI).
- **Si la medición no cumple** (en este orden, cada uno con su justificación en el plan): (1) traer las versiones con `values_list` en lugar de objetos; (2) descartar en Python los sorteos sin ningún número de la combinación en sus extracciones antes de comparar; (3) recién entonces, caché por "versión publicada más reciente".
- **Abuso**: cada consulta cuesta lo mismo (no crece con la combinación); no se agrega un límite propio de consultas. Queda como observación de operación en `quickstart.md`.

## R-05 — Validación: una función pura, compartida por la vista y la API

- **Decisión**: `dominio/simulacion.py` expone `leer_consulta(parametros: Mapping[str, str]) -> ConsultaSimulacion | ErroresConsulta | None` (`None`: sin ninguno de `n1`…`n6`, AC-1.10; errores como valores, sin excepciones, como `dominio/filtros_sorteos.py`). La usan la vista de Django y la operación de la API, de modo que el formulario y la dirección producen los mismos mensajes (RN-08, AC-3.6).
- **Parámetros** (en la dirección, todos opcionales): `n1` … `n6`, `desde`, `hasta`, `pagina`.
  - Sin ninguno de `n1`…`n6` en la dirección → sin consulta: solo el formulario y la leyenda (AC-1.10).
  - Con alguno → consulta: cada `nK` vacío → error en ese campo (AC-3.1); no entero o fuera de 0–45 → error en ese campo (AC-3.3); el mismo número en dos campos → error en el segundo (AC-3.2), comparando por valor ("7" y "07" son el mismo).
  - Parámetros repetidos (`n1=03&n1=07`) → se toma el primero (con `getlist`: `QueryDict.get` devolvería el último); parámetros desconocidos se ignoran; un `n7` no existe para el formulario y se ignora, de modo que "más de seis números" no puede llegar por el formulario; los seis campos siguen validándose (spec, casos límite).
  - `desde`/`hasta`: `AAAA-MM-DD` (lo que envía `<input type="date">`) o `dd/mm/aaaa`, con `dominio.periodos.error_de_fecha` para los mensajes de fecha imposible o mal escrita (AC-3.5); `desde > hasta` → error en "Fecha hasta" (AC-3.4, RN-07).
  - `pagina`: nunca es un error; inválida → 1, mayor que la última → la última, sin redirigir ([005] AC-10.3, AC-5.4), con `quini6.tablas.paginar` como el listado público.
- **Alternativa descartada**: un `forms.Form` de Django como única validación: la API la necesitaría igual y la vista de Next.js no la puede usar; la función pura sirve a las dos.

## R-06 — Lo que la simulación agrega sobre la comparación (RN-03, RN-12, RN-13)

- **Decisión**: `dominio.simulacion.simular(combinacion, sorteos) -> Simulacion` recorre los `ResultadoModalidad` de cada sorteo y:
  - **lista** los `CON_PREMIO` (RN-03), salvo los de una **categoría vacante**: con la información de premios publicada, la categoría alcanzada tiene `ganadores == 0` o `importe_individual == 0` (RN-12, AC-2.14). Si la información de premios no está publicada o no trae el importe, no consta que sea vacante: se lista con `importe_pendiente` (AC-2.5);
  - **cuenta** los `PENDIENTE_DETERMINACION` para la línea del resumen (RN-13);
  - **ignora** `SIN_PREMIO`, los excluidos de Premio Extra (RN-53) y los no publicados (RN-01, RN-06);
  - ordena por fecha del sorteo descendente, número de concurso descendente y modalidad en `ORDEN_MODALIDADES` (FR-009, AC-1.3);
  - cuenta premios en total y por modalidad, sin sumar importes (FR-007, RN-04);
  - informa el período: el pedido, o, sin período, la fecha del primer y del último sorteo considerado (AC-4.3).
- **Cambio compatible en la comparación**: `ResultadoModalidad` gana el campo `codigo_categoria: str | None` (el código interno de la categoría alcanzada: `PRIMER`, `SEGUNDO`, `TERCER`, `UNICO` o `GANADORA`). Hoy el código se calcula y se descarta; la simulación lo necesita para leer `ganadores` de esa categoría. No cambia ningún texto ni resultado de la comparación de jugadas.
- **Alternativa descartada**: deducir el código desde el nombre visible de la categoría: frágil ante un cambio de redacción.

## R-07 — Una app nueva sin modelos: `simulaciones`

- **Decisión**: app Django `simulaciones` con `views.py`, `urls.py` y `api.py`, sin `models.py` ni migraciones. La regla vive en `dominio/simulacion.py`; la lectura, en `resultados/consultas.py` (R-03).
- **Fundamento**: CLAUDE.md, "una app Django por módulo": la simulación es un módulo público propio (entrada de navegación propia, ruta propia, router propio). No guarda nada (RN-09), así que no necesita modelos.
- **Alternativas descartadas**: dentro de `jugadas` (la app es privada, nivel U, y la simulación no es una jugada: confundiría permisos y pruebas estructurales); dentro de `estadisticas` (otra pantalla y otra regla; mezclaría dos módulos en una vista).

## R-08 — Dirección y ruta

- **Decisión**: ruta pública `/simulacion/` en Django y en Next.js; formulario `method="get"` con `action="/simulacion/"` y los nombres `n1`…`n6`, `desde`, `hasta`. Los enlaces de página llevan todos los parámetros y el fragmento `#premios`, que apunta al `h2` del listado con `tabindex="-1"` (AC-5.5, como `#todos-los-sorteos` de [005] HU-10). Ejemplo: `/simulacion/?n1=03&n2=07&n3=11&n4=15&n5=28&n6=42&desde=2020-01-01&hasta=2021-12-31&pagina=2#premios`.
- **Fundamento**: RN-08, FR-014, NFR-001 (funciona sin scripts: un `GET` común). Las fechas viajan como `AAAA-MM-DD` porque es el valor de `<input type="date">`; el dominio también acepta `dd/mm/aaaa` (CLAUDE.md).
- **Formulario de Django**: un `GET` no necesita `?_interfaz=django` (la regla de Caddy de esa marca es para `POST`), así que no se usa `{% accion_formulario %}`.
- **Indexación**: con una consulta en la dirección, la página lleva `<meta name="robots" content="noindex">` (las combinaciones forman un espacio de direcciones sin fin y no aportan a un buscador); `/simulacion/` sin consulta queda indexable. No cambia nada visible.
- **Sección activa**: `quini6/navegacion.py` agrega `("/simulacion/", "simulacion")`; Next.js marca la misma sección.

## R-09 — API v1: una operación de lectura, nivel P

- **Decisión**: `GET /api/v1/simulacion/?n1=&…&n6=&desde=&hasta=&pagina=` en `simulaciones/api.py`, `@nivel("P")`. Respuesta `200` con `Simulacion` (consulta normalizada, resumen, página de premios) o con `consulta: null` si no hubo combinación (AC-1.10); `422` Problem Details con errores por campo y claves del catálogo si la combinación o el período son inválidos. Contrato en [contracts/api.md](contracts/api.md).
- **Convenciones vigentes** ([003] `contracts/api.md` § 1): importes como cadena decimal; fechas `AAAA-MM-DD`; nombres de esquema únicos entre módulos (`SimulacionResultado`, `PremioSimulado`, `ResumenSimulacion`, `ConsultaSimulada`); paginación con `pagina`, `paginas`, `total`, `desde`, `hasta` como `GET /sorteos/`. Next.js nunca decide nada: muestra lo que la API calcula.
- **Por qué `422` y no `200` con errores**: es lo que ya hace Estadísticas para una consulta inválida; Next.js muestra los errores por campo con los mismos textos que Django.

## R-10 — Interfaz: composición propia sobre componentes existentes y un componente nuevo

- **Decisión**: composición "Simulación" propuesta en [contracts/patrones.md](contracts/patrones.md) § 1 (pasa a `ui/patrones.md` § 5.6 al aprobarse), con los componentes existentes (`PageHeader`, `Callout`, `ListaDatos`, `BarraResultados`, `DataTable`, `Pagination`, `EmptyState`, `Insignia`, bolilla) y **uno nuevo**: `CampoCombinacion` (seis campos "Número 1" a "Número 6"), propuesto en § 2.
- **Fundamento**: la pantalla no es un "listado con filtros" (la combinación es obligatoria y el botón es principal, D-03) ni Estadísticas (otra regla y otro resultado); CLAUDE.md pide proponer el patrón y esperar su aprobación (NFR-006). Los seis campos los eligió el responsable (Clarifications, `/speckit-clarify`).
- **Campos**: `type="text"`, `inputmode="numeric"`, `maxlength="2"`, `autocomplete="off"`, sin `pattern` ni `required` (la validación es del servidor, con los textos del catálogo; el formulario lleva `novalidate`, como los demás formularios del proyecto). Ni `type="number"` (flechas, acepta "1e1" y no admite el cero inicial a la vista).
- **Scripts**: ninguno propio. El botón "Simular" usa el estado "Simulando…" del mecanismo común (`data-trabajando` en Django, `BotonEnviar` en Next.js). **Sin validación previa en el cliente**: es una consulta `GET` sin efectos y el servidor responde en el mismo recorrido con los mismos textos; una validación previa sería un tercer lugar con las reglas (Const. XI). Si la revisión con usuarios lo pide, se agrega después con los casos compartidos. **Excepción aprobada por el responsable (13/12/2026, `/speckit-analyze` I4)** a la convención de `CLAUDE.md` "validación previa con los mismos textos del servidor": no aplica a consultas `GET` sin efectos.
- **Next.js**: componente de servidor (`frontend/src/app/simulacion/page.tsx`); `CampoCombinacion` también de servidor. Presupuesto de JS (R-24 de [003]): ninguna dependencia nueva de cliente; se mide con `npm run lhci`.

## R-11 — Textos

- **Decisión**: claves nuevas `sim.*` en `dominio/mensajes.py`, listadas en [contracts/mensajes.md](contracts/mensajes.md) con ‡ (redacción a aprobar antes de implementar). Se reutilizan sin cambios los textos de la comparación (nombres de modalidad y de categoría, "Información de premios pendiente de publicación", "Información en revisión", `comp.*`), por RN-02.
- **Nombres de modalidad**: la spec usa los nombres de [001] ("Primer Sorteo", "Premio Extra") en sus ejemplos; la aplicación muestra hoy los de `Modalidad.nombre` ("TRADICIONAL", "POZO EXTRA", rediseño del 08/12/2026). Por RN-02 ("los mismos textos que la comparación"), la simulación muestra los nombres vigentes de la aplicación. No hace falta enmendar la spec: sus ejemplos son ilustrativos.
- **Plurales**: `sim.sorteos_considerados` / `_uno`, `sim.premios` / `_uno`, `sim.pendientes` / `_uno` con `{% msg_cantidad %}` / `msgCantidad()`.

## R-12 — Pruebas

- **Dominio** (`tests/unit/test_simulacion.py`): `leer_consulta` con cada error de AC-3.1 a AC-3.5 y los casos de la dirección; `simular` con un caso por regla de premios (AC-2.1 a AC-2.14), orden, conteos, vacante, pendientes y período. **Prueba de coherencia (SC-002)**: para un conjunto de ≥ 30 combinaciones y sorteos de prueba, cada renglón de `simular` es igual al `ResultadoModalidad` correspondiente de `comparar_jugada`.
- **Comparación** (`tests/unit/test_comparacion.py`): las pruebas de [001] AC-5.11 pasan a AC-2.15 (sorteo de 2015 con premio determinado).
- **Lectura** (`tests/integration/test_006_simulacion.py`): `datos_publicados` nunca devuelve valores de Borrador u Observado (AC-2.6); cuenta de consultas constante (`django_assert_max_num_queries`); rendimiento (R-04).
- **Vista y API**: respuestas sin sesión (AC-1.1), igual para un administrador (AC-1.8), `422` con errores por campo, página fuera de rango, `noindex`, sin escrituras (`Jugada.objects.count()` sin cambios, SC-008).
- **Contratos**: `manage.py exportar_contratos` + prueba de contrato de la API y del catálogo (claves `sim.*`).
- **Estructural**: `dominio/simulacion.py` no importa Django; `simulaciones` no importa `jugadas.servicios` ni escribe modelos.
- **E2E** (`e2e/recorridos/006-hu0N-*.spec.ts`): un guion por historia con `getByRole`/`getByLabel` y textos del catálogo, axe, 360 px sin desplazamiento horizontal, sin scripts; contra Django y, detrás de Caddy, contra Next.js (`E2E_RUTAS_NEXT` con `/simulacion*`). `preparar_e2e` agrega un escenario con sorteos de 2015 y 2025 que cubren las reglas, una categoría vacante, un premio sin importe y una modalidad en revisión.

## R-13 — Constitución, principio VIII (RN-11)

- **Decisión**: RN-11 **cumple** el principio VIII sin enmienda. El principio prohíbe aplicar "automáticamente las reglas actuales a sorteos históricos **cuando no correspondan**"; RN-11 las aplica por decisión expresa del responsable (13/12/2026), que declara que corresponden a todo el histórico cargado, y cada sorteo se evalúa solo en las modalidades que tiene como aplicables ([001] RN-13). Las categorías que las fuentes informan fuera del catálogo antes del 18/06/2024 no se cargan ([004] RN-04) y siguen marcadas en la extracción ([002] RN-25): no se inventa ninguna regla ni dato.
- **Registro**: Constitution Check del plan, fila VIII. Si el responsable prefiere dejarlo explícito en la constitución, la alternativa es una enmienda PARCHE del principio VIII que agregue "o por decisión expresa del responsable del proyecto, registrada en una especificación", sin tocar el resto (memoria del proyecto: enmiendas mínimas).

## R-14 — Documentos de specs anteriores

- **Decisión**: al cerrar la feature se agrega una nota de enmienda en [001] `spec.md`, en RN-33, AC-5.11 y las dos filas de casos límite, con un enlace a la spec 006 y sin reescribirlas (como hizo [005] con [003] y [004]). `ui/patrones.md` gana § 5.6 y la entrada del inventario (§ 7) al aprobarse la propuesta.
