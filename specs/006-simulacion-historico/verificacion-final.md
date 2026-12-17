# Verificación final — spec 006 (T051, T052)

**Fecha**: 14/12/2026 · **Rama**: `006-simulacion-historico` · **Entorno**: Windows 11, SQLite (`pytest` y E2E, datos de `preparar_e2e` en `e2e.sqlite3`), Django 5.2 (`runserver` en el puerto 8001, `QUINI6_DEBUG=1`), Next.js 16 (compilación de producción, `next start` en el 3000) detrás de Caddy (`quini6-proxy-e2e-006`, puerto 8088, `QUINI6_RUTAS_NEXT="/simulacion*"`). El 8080 lo ocupa otro proyecto, por eso el enrutador de pruebas usa el 8088. La medición de § 4 es contra PostgreSQL 16 (entorno paritario, `docker compose up -d db`).

## 1. Suites

| Suite | Resultado |
|-------|-----------|
| `pytest` (unitarias, integración, API) | 3.194 pasan, 64 omitidas, 0 fallas (12 min, SQLite; incluye `test_006_rendimiento.py`) |
| `ruff check .` | limpio |
| `npm run lint -w frontend` / `typecheck` / `test` (Vitest) | limpio / limpio / 47 archivos, 221 pasan |
| `npm run css` | compila |
| E2E contra **Django**, guiones `006-hu01` a `006-hu05` (5 proyectos: escritorio, móvil 360 px, sin scripts, oscuro, movimiento reducido) | **235 pasan**, 0 fallas (hu01 35, hu02 70, hu03 50, hu04 40, hu05 40) |
| E2E contra **Next.js** detrás de Caddy, los mismos guiones (`E2E_RUTAS_NEXT="/simulacion*"`, `E2E_CONVIVENCIA=1`) | **235 pasan**, 0 fallas |
| E2E de regresión por el borde de error (`005-hu04-formularios`, `005-hu06-ingreso`, escritorio y móvil) contra Django (al cerrar T040) | 44 pasan, 0 fallas |
| E2E de regresión por la paginación (`006-hu05`, `005-hu05-listados`, `005-hu09-tablas`, `sin-scripts`) contra Django (al cerrar T049) | 113 pasan, 31 omitidos, 1 falla: `[sin-scripts] 005-hu05-listados` AC-5.10 (§ 7): 4.221 px > 4.000, **también falla en `HEAD`** sin los cambios de esta feature |

Cada guion de 006 comprueba, además de sus criterios, axe sin incidencias críticas ni graves (salvo en "sin scripts", donde axe no corre), ausencia de desplazamiento horizontal y, contra Next.js, qué interfaz atendió cada página (`X-Interfaz`).

## 2. Presupuesto de JavaScript (T051, [003] R-24)

`npm run lhci -- --base <base> --ingreso http://127.0.0.1:8001 --rutas <ruta>`: Lighthouse 12, perfil móvil (4G lento simulado, CPU ×4), 5 corridas por caso, mediana, mismo equipo. Next.js comprimido con gzip por `next start`. Para tener un piso de comparación medido el mismo día, `/resultados/` se conmutó a Next.js solo durante su medición.

| Caso | Interfaz | LCP (ms) | CLS | TBT (ms) | JavaScript transferido (kB) |
|------|----------|---------:|----:|---------:|----------------------------:|
| `/simulacion/` sin consulta | Next.js (8088) | 1746 | 0,000 | 217 | **173,5** (comprimido) |
| `/simulacion/?n1=03…n6=42` (con premios) | Next.js (8088) | 1933 | 0,000 | 175 | **173,5** (comprimido) |
| `…&desde=2025-02-01&hasta=2025-02-28&pagina=2` | Next.js (8088) | 1924 | 0,000 | 186 | **173,5** (comprimido) |
| `/resultados/` (referencia pública) | Next.js (8088) | 1934 | 0,000 | 185 | 175,4 (comprimido) |
| `/simulacion/` sin consulta | Django (8001) | 2173 | 0,000 | 66 | 181,5 sin comprimir · ≈ 59,8 comprimido |
| `/simulacion/?n1=03…n6=42` (con premios) | Django (8001) | 2203 | 0,000 | 67 | 181,5 sin comprimir · ≈ 59,8 comprimido |
| `…&pagina=2` | Django (8001) | 2181 | 0,000 | 55 | 181,5 sin comprimir · ≈ 59,8 comprimido |
| `/resultados/` (referencia) | Django (8001) | 2485 | 0,000 | 42 | 185,7 sin comprimir · ≈ 61,2 comprimido |

**Lectura**:

- **JavaScript en Next.js**: 173,5 kB en los tres casos, el mismo valor con y sin consulta y en la página 2: la consulta no carga nada. Es **1,9 kB menos que `/resultados/`** (175,4 kB) y unos 43,5 kB sobre el piso de Next.js 16 + React 19 (≈ 130 kB). Dentro de la desviación aprobada para las públicas (22/11/2026: "lo más bajo posible sobre ese piso").
- **Sin JavaScript nuevo** (R-10 de 006): `frontend/src/app/simulacion/` no tiene ningún archivo `"use client"`. El único fragmento propio de la ruta en la compilación (`page_client-reference-manifest`) pesa 3,3 kB comprimido y solo contiene componentes de cliente comunes que ya existían (`next/link`, botón de envío); el resto son los fragmentos del diseño común, los mismos de `/resultados/`.
- **Django**: el servidor de desarrollo no comprime, por eso Lighthouse informa 181,5 kB. Comprimidos con gzip, los cinco scripts comunes de `base.html` (HTMX, Alpine con `anchor` y `focus`, `ui.js`) suman ≈ 59,8 kB; `/simulacion/` no agrega ninguno (`/resultados/` agrega `resultados.js`, 1,4 kB). En producción los sirve WhiteNoise comprimidos.
- **LCP** < 2,5 s y **CLS** 0 en todos los casos. **TBT** de Next.js entre 175 y 217 ms: sin consulta queda 17 ms por encima de la advertencia de 200 ms, como `/resultados/` en la línea base de [003] (218 ms); el presupuesto de TBT es de advertencia (`warn`) y la medición corrió con otros procesos de prueba en el mismo equipo.

## 3. Escenarios manuales (T052, quickstart § 3)

Se recorrieron con los guiones E2E (cada uno corre en los cinco proyectos, es decir, 1280 y 360 px, claro y oscuro, sin scripts, y en las dos interfaces), con capturas en [`capturas/`](capturas/) (360 y 1280 px × claro y oscuro × Django y Next.js) y con comprobaciones propias en el navegador automatizado (Chromium con `es-AR`). **No los recorrió una persona a mano.**

### A. Simular sin cuenta (HU-01)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| A.1 Portada → "Simulación": título, bajada, leyenda, formulario vacío; no pide ingresar; "Simulación" marcada como actual | `006-hu01` "sin sesión, 'Simulación' muestra el formulario vacío…" (AC-1.1, AC-1.6, AC-1.10); capturas `hu01-formulario-*` | ✅ |
| A.2 Combinación con premios: resumen ordenado, período completo, sorteos y premios por modalidad, del más reciente al más antiguo, sin total | `006-hu01` "simular una combinación con premios…" (AC-1.1, AC-1.3, AC-1.4); capturas `hu01-con-premios-*` | ✅ |
| A.3 El número de concurso abre el detalle público | `006-hu01` "cada renglón muestra el premio y el número lleva al detalle…" (AC-1.2) | ✅ |
| A.4 Combinación sin premios: mensaje con los sorteos considerados | `006-hu01` AC-1.5; capturas `hu01-sin-premios-*` | ✅ |
| A.5 Con sesión: ninguna jugada nueva, "Simulación" vuelve vacía; un administrador ve lo mismo | `006-hu01` AC-1.7 y AC-1.8; `tests/api/test_simulacion_api.py` (SC-008, sin escrituras) | ✅ |
| A.6 Cronómetro desde la portada (SC-001) | Recorrido automatizado propio sin sesión: portada → "Simulación" → seis números → "Simular" → listado: Django 347 ms (1280 px) y 343 ms (360 px); Next.js 431 y 455 ms | ✅ automático; **falta el cronómetro con una persona** (el tiempo medido no incluye leer ni escribir) |

### B. Reglas de premios (HU-02)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| Las 13 filas de la tabla (AC-2.1 a AC-2.12, AC-2.14) | `006-hu02-reglas`: un caso por fila, con el sorteo y la combinación de `DATOS_006.reglas`, comparando modalidad, aciertos, categoría e importe; `tests/integration/test_006_preparar_e2e.py` comprueba cada caso de `preparar_e2e` con `comparar_jugada` | ✅ |
| Jugada anterior al 18/06/2024 (AC-2.15) | `006-hu02` "AC-2.15: la jugada de 2015 registrada antes de publicar muestra su premio" | ✅ |
| Cotejo "a mano" con el detalle público (SC-002) | `tests/unit/test_simulacion.py::test_coherencia_con_la_comparacion_de_una_jugada`: 11 combinaciones × 8 sorteos = 88 pares (2015 y 2025), cada renglón igual al de `comparar_jugada`, que es la que usa el detalle | ✅ automático; **el cotejo por una persona no se hizo** |

### C. Errores (HU-03)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| C.1 "Número 3" vacío | `006-hu03` "un campo vacío" (formulario y dirección); capturas `hu03-errores-combinacion-*`, `f-sin-scripts-vacio-*` | ✅ |
| C.2 "07" y "7" | `006-hu03` "un número repetido con otra escritura (07 y 7)" (AC-3.2) | ✅ |
| C.3 "50" y "ab" | `006-hu03` "un número fuera de rango (50)" y "un texto en lugar de un número (ab)" (AC-3.3) | ✅ |
| C.4 Fechas invertidas | `006-hu03` "fechas invertidas en la dirección" y "desde el formulario" (AC-3.4); capturas `hu03-errores-fechas-*` | ✅ |
| C.5 `desde=2020-02-31` en la dirección | `006-hu03` "una fecha inexistente en la dirección…" (AC-3.5, AC-3.6) y "las fechas válidas escritas como dd/mm/aaaa quedan en sus campos" | ✅ |
| C.6 Lector de pantalla (AC-3.7) | Automático: resumen de errores con `role="alert"`, enlaces a cada campo, `aria-invalid` y `aria-describedby` (`006-hu03`, axe) | ⏳ **pendiente la revisión con NVDA** (§ 7) |

### D. Período (HU-04)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| D.1 01/01/2020 a 31/12/2021 | `006-hu04` AC-4.1 (formulario y `dd/mm/aaaa` en la dirección); capturas `hu04-periodo-*` | ✅ |
| D.2 Solo "Fecha desde" / solo "Fecha hasta" | `006-hu04` AC-4.2, AC-4.3 | ✅ |
| D.3 Período sin sorteos | `006-hu04` AC-4.4; capturas `hu04-periodo-sin-sorteos-*` | ✅ |
| D.4 Sorteo en un extremo | `006-hu04` AC-4.5 (primer y último sorteo de la serie; un día adentro, dos menos) | ✅ |

Además, los campos de fecha son `<input type="date">` sin `showPicker()` (D-27; `vigilarShowPicker` en `006-hu04`).

### E. Páginas y dirección (HU-05)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| E.1 "Premios 1 a 20 de 24", página 2 en "Premios" con la consulta | `006-hu05` AC-5.1, AC-5.5 (con y sin scripts; la página 2 abre en `#premios` y el siguiente Tab va al primer renglón); capturas `hu05-pagina-2-*`, `f-sin-scripts-pagina-2-*` | ✅ |
| E.2 Recargar, "Atrás", otra ventana sin y con sesión | `006-hu05` AC-5.3 y AC-5.2 / SC-005 | ✅ |
| E.3 `pagina=99` y `pagina=0` | `006-hu05` AC-5.4 (también `abc`), sin redirigir; capturas `hu05-fuera-de-rango-*` | ✅ |
| E.4 Números desordenados | `006-hu05` AC-5.6 | ✅ |

Con una consulta, la página lleva `<meta name="robots" content="noindex">` en las dos interfaces; sin consulta, no (R-08; `006-hu05` y `test_vista_noindex_solo_con_consulta`).

### F. Sin scripts, 360 px y accesibilidad (NFR-001 a NFR-003, SC-007)

| Paso | Cubierto por | Resultado |
|------|--------------|-----------|
| A.2, C.1 y E.1 sin scripts y a 360 px | Proyectos `sin-scripts` y `movil` de `006-hu01`, `hu03` y `hu05`; capturas `f-sin-scripts-*-360-claro-{django,next}` | ✅ |
| Sin desplazamiento horizontal a 360 px | `sinDesplazamientoHorizontal` en todos los casos de 006; el guion de capturas lo midió en las 60 capturas nuevas (ninguna supera el ancho) | ✅ |
| Contraste AA en ambos temas | axe en `oscuro` y claro; contraste ≥ 4,5 de la página actual de la paginación medido en `006-hu05` (axe no lo detectaba, § 6) | ✅ |
| "Simulación" marcada como actual | `006-hu01` (`aria-current="page"`) | ✅ |
| Capturas 360 y 1280 px | [`capturas/`](capturas/): `hu01-*`, `hu03-*`, `hu04-*`, `hu05-*` (360/1280 × claro/oscuro × Django/Next.js) y `f-sin-scripts-*` | ✅ revisadas |

## 4. Medición (quickstart § 4, NFR-004, SC-003)

**Entorno** (14/12/2026): PostgreSQL 16.16 (servicio `db` de `compose.yaml`, imagen `postgres:16`), publicado en el puerto 55432 del host porque el 5432 lo ocupa un PostgreSQL 17 de Windows ajeno al proyecto; base aparte `quini6_medicion`. No hay histórico real cargado en el entorno paritario: se usó el **conjunto sintético** de `test_006_rendimiento.py` (semilla 6): 1.300 concursos, 6.500 modalidades, 5.200 versiones de números, 6.500 de premios y 11.700 categorías, todo publicado, con `ANALYZE`. Servidor `runserver --noreload` con `QUINI6_DEBUG=1` (más lento que producción: cifras conservadoras); medición por HTTP desde la solicitud hasta leer el cuerpo completo, con una solicitud de calentamiento que no cuenta. El contenedor y el volumen de medición se eliminaron al terminar.

20 combinaciones distintas sin período (semilla 2006), corrida 1; las 40 respuestas fueron `200` con 1.300 sorteos considerados:

| # | Combinación | HTML `/simulacion/` (s) | API `/api/v1/simulacion/` (s) | Premios |
|---|-------------|------------------------:|------------------------------:|--------:|
| 1 | 03-04-20-25-35-41 | 0,214 | 0,204 | 4 |
| 2 | 04-15-35-41-43-45 | 0,210 | 0,203 | 2 |
| 3 | 12-13-18-28-35-42 | 0,229 | 0,308 | 5 |
| 4 | 04-12-13-24-28-43 | 0,240 | 0,225 | 3 |
| 5 | 01-18-20-23-29-34 | 0,219 | 0,270 | 1 |
| 6 | 08-11-19-25-26-27 | 0,228 | 0,235 | 5 |
| 7 | 06-12-38-40-41-42 | 0,237 | 0,196 | 8 |
| 8 | 11-25-30-34-38-40 | 0,248 | 0,212 | 4 |
| 9 | 03-29-33-34-38-43 | 0,225 | 0,247 | 4 |
| 10 | 03-12-30-39-40-45 | 0,243 | 0,239 | 7 |
| 11 | 00-04-19-27-29-33 | 0,243 | 0,249 | 3 |
| 12 | 11-15-29-32-36-37 | 0,219 | 0,260 | 5 |
| 13 | 09-12-21-23-35-42 | 0,233 | 0,256 | 4 |
| 14 | 05-12-16-29-32-35 | 0,299 | 0,281 | 3 |
| 15 | 03-06-07-08-32-44 | 0,378 | 0,256 | 1 |
| 16 | 05-22-24-30-38-39 | 0,262 | 0,314 | 4 |
| 17 | 00-05-25-29-34-40 | 0,263 | 0,239 | 3 |
| 18 | 19-21-23-33-38-39 | 0,223 | 0,306 | 3 |
| 19 | 02-16-17-32-37-43 | 0,215 | 0,236 | 6 |
| 20 | 07-11-23-33-40-42 | 0,223 | 0,233 | 0 |

| Corrida | Interfaz | Mínimo (s) | Mediana (s) | Máximo (s) | < 2 s |
|---------|----------|-----------:|------------:|-----------:|------:|
| 1 | HTML | 0,210 | 0,231 | 0,378 | 20/20 |
| 1 | API | 0,196 | 0,243 | 0,314 | 20/20 |
| 2 | HTML | 0,176 | 0,226 | 0,274 | 20/20 |
| 2 | API | 0,191 | 0,229 | 0,295 | 20/20 |

- **Por debajo de 2 s: 20 de 20** en las dos corridas, HTML y API (máximo 0,378 s; margen ≈ 5×). No hizo falta ninguna medida de research R-04.
- **`test_006_rendimiento.py` (T050, umbral 1,5 s)**: pasa tres veces en cada motor. Contra PostgreSQL se corrió con el `.venv` del proyecto más `psycopg[binary]==3.2.13` instalado aparte (`pip install --target` en una carpeta temporal, cargada por `PYTHONPATH`), porque `.venv` no tiene el extra `prod` (ver § 7); para repetirlo, instalar el extra `prod` o hacer lo mismo. PostgreSQL 16: entre 0,216 y 0,253 s por combinación; SQLite: entre 0,158 y 0,253 s.
- **Sorteos con Siempre Sale sin categoría ganadora publicada (paso 4, D-01)**: no se pudo contar en el entorno paritario porque no tiene el histórico real. Como dato complementario, la base SQLite de desarrollo (599 concursos extraídos, 02/01/2020 a 31/12/2025, leída en solo lectura) tiene **0** sobre 599 con Siempre Sale publicado: no supera el umbral de 10. En esa base, el concurso 3256 (30/03/2025) figura con la categoría ganadora de Siempre Sale en 1 acierto, probable error de extracción (fuera de esta feature).
- No se midió con gunicorn y `DEBUG=0` (gunicorn no corre en Windows); con el margen observado, el riesgo es bajo.

## 5. Criterios de éxito

| Criterio | Evidencia | Resultado |
|----------|-----------|-----------|
| SC-001 (de la navegación al resultado en < 1 min, sin sesión) | `006-hu01` AC-1.1; recorrido automatizado de § 3.A.6: < 0,5 s en las dos interfaces, sin contar el tiempo humano | ✅ automático; el cronómetro con una persona queda para el responsable |
| SC-002 (100 % de los renglones coincide con el cotejo) | `test_coherencia_con_la_comparacion_de_una_jugada` (88 pares, 2015 y 2025); `006-hu02` (13 reglas + AC-2.15 contra el detalle público) | ✅ |
| SC-003 (95 % < 2 s con ~1.300 sorteos) | § 4: 20 de 20 por debajo de 2 s contra PostgreSQL 16 con 1.300 sorteos sintéticos (máximo 0,378 s); T050 pasa en PostgreSQL y SQLite | ✅ (con datos sintéticos; falta repetirlo con el histórico real) |
| SC-004 (todo intento inválido muestra qué corregir y ningún resultado) | `006-hu03` (formulario y dirección, con y sin scripts); `tests/api/test_simulacion_api.py` (`422` por campo); `test_vista_errores_escritos_a_mano_en_la_direccion` | ✅ |
| SC-005 (misma dirección, mismo resultado, con o sin sesión) | `006-hu05` AC-5.2, AC-5.3; API: mismo resultado con y sin sesión | ✅ |
| SC-006 (sin totales, estimaciones, $ 0,00, vacantes, sugerencias ni información no publicada) | `006-hu01` AC-1.4; `006-hu02` AC-2.6, AC-2.14; `test_vista_sin_total_ni_suma_de_importes`; esquemas de la API sin totales (`test_simulacion_api.py`, RN-04); revisión de las capturas | ✅ |
| SC-007 (sin scripts, 360 px, sin desplazamiento, axe) | § 3.F; los cinco guiones en los cinco proyectos y las dos interfaces | ✅ |
| SC-008 (simular no cambia las jugadas) | `006-hu01` AC-1.7 ("Mis jugadas" antes y después); `test_simulacion_api.py` (sin escrituras) | ✅ |

## 6. Defectos encontrados en la verificación (corregidos)

| Dónde | Defecto | Corrección |
|-------|---------|------------|
| Campos con error, todos los formularios (`ui/dominio.css`) | El borde de error de `.campo--error` nunca se aplicaba: lo anulaba `.campo :is(input[type="text"], …)` por especificidad | Regla con la misma especificidad y borde de 2 px en `--q-danger-text` (T040) |
| Paginación común, todos los listados (`templates/ui/_paginacion.html`, `pagination.tsx`) | Página actual ilegible: en Django, blanco sobre blanco (`bg-surface` ganaba a `bg-primary`); en oscuro, en las dos interfaces, blanco sobre celeste claro (`bg-primary` es el color de los enlaces) | Clases separadas y `bg-primary-solid`: contraste comprobado en claro y oscuro en las dos interfaces; `006-hu05` lo mide (T049) |
| Next.js, `422` con fechas `dd/mm/aaaa` | Las fechas escritas como `dd/mm/aaaa` se perdían al volver con errores | `valorDeFecha` normaliza con `aIso`; Django, `valor_iso` en la vista (backend-engineer) |
| Next.js sin consulta | Cargaba en los campos las fechas de la dirección sin combinación | Solo con un `422` (AC-1.10; caso nuevo en `006-hu04`) |

## 7. Pendientes conocidos

- **Revisión con NVDA de AC-3.7** (quickstart § 3.C.6, T040): anuncio del resumen de errores y del error de cada campo, a cargo del responsable.
- **Falla previa `[sin-scripts] 005-hu05-listados` AC-5.10**: "Administrar sorteos" mide 4.221 px > 4.000 a 1280 px sin scripts; falla igual en `HEAD` sin los cambios de esta feature (no la causa 006).
- **Controles con borde de Tailwind sin el borde de error**: el arreglo de `.campo--error` no alcanza a los controles que llevan su borde con clases de Tailwind (`templates/ui/_filtros.html`, `frontend/src/components/filtros.tsx`, `templates/resultados/admin/eliminar.html`). Fuera del alcance de la feature.
- **Dos correcciones globales que cambian el aspecto fuera de la Simulación**: el borde de error de `.campo--error` (todos los formularios con errores) y el color de la página actual de la paginación (todos los listados paginados, en las dos interfaces). Conviene que el responsable las vea en las capturas antes de publicar.
- **SC-001 y SC-002 con personas**: el cronómetro (A.6) y el cotejo a mano (B) se cubrieron de forma automática.
- **§ 4 con el histórico real**: medición y conteo de D-01 en PostgreSQL con el histórico completo cargado, cuando exista en el entorno paritario.
- **`psycopg` no está en `.venv`** (extra `prod`): `pytest` contra PostgreSQL no corre en local sin instalarlo.
- **Concurso 3256 en la base de desarrollo**: Siempre Sale con categoría ganadora de 1 acierto; revisar la extracción ([002]).
