# Línea base de la feature 005 (T003)

**Fecha**: 30/11/2026 · **Commit**: `dd5409f` (rama `005-sistema-diseno-patrones`, antes de cualquier cambio de interfaz; con los datos de prueba de T011 ya aplicados: 137 sorteos, 105 de la ampliación con todos sus bloques publicados) · **Guion**: `npm run capturas -w e2e` (T001, 40 estados × 360/768/1280 px × claro/oscuro)

**Carpetas** (no versionadas, `.gitignore`): `e2e/capturas/2026-11-30-django/` (Django directo, `runserver` con la base E2E) y `e2e/capturas/2026-11-30-next/` (compilación de producción de Next.js detrás de Caddy, con todas las pantallas en `QUINI6_RUTAS_NEXT`). Cada una tiene 240 capturas y `medidas.json`.

**Entorno de Next.js**: Caddy publicado en `localhost:8088` (el 8080 lo ocupaba otro servicio; quickstart de [003] § 2), Next.js de producción en `:3001` (`QUINI6_API_INTERNA=http://127.0.0.1:8000`, `QUINI6_ORIGEN_PUBLICO=http://localhost:8088`) y Django en `:8000` con la base E2E.

## Alto de página y bloque de encabezado (tema claro)

"Bloque 360" = alto del bloque ruta + "Volver" + título a 360 px en las pantallas de Administración (base de [005] AC-8.3; "—" = sin ruta de navegación).

| # | Estado | Django 360 | Django 1280 | Next 360 | Next 1280 | Bloque 360 Django | Bloque 360 Next |
|--:|--------|-----------:|------------:|---------:|----------:|------------------:|----------------:|
| 1 | `resultados` | 30.107 | 7.402 | 30.107 | 7.402 | — | — |
| 2 | `buscar-con-coincidencia` | 2.381 | 1.960 | 2.381 | 1.960 | — | — |
| 3 | `buscar-sin-coincidencia` | 1.232 | 938 | 1.232 | 938 | — | — |
| 4 | `detalle-sorteo` | 2.381 | 1.960 | 2.381 | 1.960 | — | — |
| 5 | `estadisticas` | 3.554 | 3.299 | 3.554 | 3.299 | — | — |
| 6 | `estadisticas-numero` | 3.642 | 3.363 | 3.642 | 3.363 | — | — |
| 7 | `ingresar` | 824 | 800 | 824 | 800 | — | — |
| 8 | `crear-cuenta` | 906 | 800 | 906 | 800 | — | — |
| 9 | `404` | 1.510 | 886 | 1.492 | 886 | — | — |
| 10 | `404-sorteo` | 814 | 800 | 1.039 | 800 | — | — |
| 11 | `403` | 814 | 800 | 814 | 800 | — | — |
| 12 | `mis-jugadas` | 1.970 | 850 | 1.970 | 850 | — | — |
| 13 | `registrar-jugada` | 1.728 | 1.319 | 1.784 | 1.372 | — | — |
| 14 | `detalle-jugada` | 1.685 | 1.024 | 1.685 | 1.024 | — | — |
| 15 | `editar-jugada` | 1.749 | 1.340 | 1.784 | 1.372 | — | — |
| 16 | `eliminar-jugada` | 814 | 800 | 814 | 800 | — | — |
| 17 | `mis-jugadas-vacia` | 814 | 800 | 814 | 800 | — | — |
| 18 | `administracion` | 814 | 800 | 814 | 800 | 76 | 76 |
| 19 | `sorteos` | 27.393 | 10.975 | 27.366 | 13.486 | 76 | 76 |
| 20 | `sorteos-filtrado` | 2.594 | 1.326 | 2.594 | 1.326 | 76 | 76 |
| 21 | `sorteos-error` | 28.165 | 11.241 | 28.138 | 13.752 | 76 | 76 |
| 22 | `sorteos-menu` | 27.393 | 10.975 | 27.366 | 13.486 | 76 | 76 |
| 23 | `panel-publicado` | 3.579 | 3.173 | 3.579 | 3.173 | 160 | 160 |
| 24 | `panel-borrador` | 3.656 | 3.146 | 3.656 | 3.146 | 160 | 160 |
| 25 | `numeros` | 1.363 | 1.115 | 1.363 | 1.115 | 264 | 264 |
| 26 | `premios` | 2.982 | 1.697 | 2.958 | 1.697 | 264 | 264 |
| 27 | `publicar` | 1.128 | 920 | 1.140 | 932 | 240 | 240 |
| 28 | `modificar` | 1.223 | 990 | 1.223 | 990 | 200 | 200 |
| 29 | `historial` | 814 | 800 | 814 | 800 | 200 | 200 |
| 30 | `eliminar-sorteo` | 1.198 | 930 | 1.222 | 930 | 176 | 200 |
| 31 | `cargar-a-mano` | 1.137 | 1.016 | 1.137 | 1.016 | 160 | 160 |
| 32 | `cargar-sorteo` | 1.316 | 957 | 1.336 | 977 | 100 | 100 |
| 33 | `extracciones` | 6.656 | 2.172 | 6.656 | 2.172 | 200 | 200 |
| 34 | `extracciones-filtrado` | 6.656 | 2.172 | 6.656 | 2.172 | 200 | 200 |
| 35 | `extraccion` | 892 | 800 | 892 | 800 | 200 | 200 |
| 36 | `extraccion-sorteo` | 2.281 | 1.744 | 2.341 | 1.804 | 184 | 184 |
| 37 | `eliminar-extraccion` | 6.656 | 2.172 | 1.062 | 870 | 200 | — |
| 38 | `permisos` | 1.355 | 1.133 | 1.355 | 1.133 | 76 | 76 |
| 39 | `quitar-permiso` | 842 | 800 | 842 | 800 | 180 | 180 |
| 40 | `sorteo-inexistente-admin` | 814 | 800 | 1.153 | 800 | 76 | 76 |

## Referencias para los criterios de éxito

- **SC-003** ("Administrar sorteos" con 50 sorteos por página, `sorteos`): Django **27.393 px** a 360 y **10.975 px** a 1280; Next.js **27.366** y **13.486**. Meta: ≤ 12.000 y ≤ 4.000.
  - **Después de HU-05 (01/12/2026, T100)**, Django con los datos de `preparar_e2e`: **9.623 px** a 360 y **3.724 px** a 1280 (cumple). Lo que más cambió: el resumen de una línea en "Modalidad" (AC-5.5), la tarjeta compacta a 360 px con el ⋮ arriba a la derecha y el ⋮ de 36 px desde 768 px. Medida final en las dos interfaces: § "HU-09".
- **HU-10** ("Todos los sorteos" sin paginar, `resultados`, 137 sorteos): **30.107 px** a 360 en las dos interfaces.
- **SC-002**: ningún estado tiene desplazamiento horizontal a 360 px, salvo `404` (la página técnica de Django por `QUINI6_DEBUG=1` en las dos corridas: no es una pantalla de la aplicación).

## Diferencias entre interfaces vistas en la línea base (SC-007)

- `ingresar`, `crear-cuenta`: los botones visibles no coinciden (se revisa con `compararConDjango` en HU-01, AC-1.8).
- `registrar-jugada`, `editar-jugada`, `premios`, `publicar`, `eliminar-sorteo`, `cargar-sorteo`, `extraccion-sorteo`, `404-sorteo`, `sorteo-inexistente-admin`: altos distintos (de 12 a 339 px).
- `sorteos` a 1280 px: Next.js mide 2.511 px más que Django.
- `eliminar-extraccion`: la extracción elegida estaba en curso; Django redirige al listado y Next.js dibuja una página sin `h1` (UX-NAV-03). El guion ya elige una extracción terminada para las corridas siguientes.

## JavaScript por pantalla (SC-009, `npm run lhci`)

`npm run lhci -- --base http://localhost:8088 --ingreso http://127.0.0.1:8000` (compilación de producción detrás de Caddy, 5 corridas por pantalla, mediana). JavaScript del navegador en kB comprimidos ([003] R-24: privadas ≤ 200 kB; públicas, lo más cerca posible del piso de Next.js, ≈ 130 kB):

| Pantalla | JS (kB) | LCP (ms) | CLS | TBT (ms) |
|----------|--------:|---------:|----:|---------:|
| `/resultados/` (pública) | 172,6 | 1.869 | 0,000 | 321 |
| `/estadisticas/` (pública) | 176,9 | 1.765 | 0,000 | 214 |
| `/mis-jugadas/` (privada) | 170,8 | 1.510 | 0,000 | 168 |
| `/administracion/extracciones/` (privada) | 192,0 | 1.727 | 0,000 | — |

## Verificación R-19

T024 (30/11/2026), con la compilación de producción de Next.js (`npm run build -w frontend` + `next start`) detrás de Caddy, todas las pantallas en `QUINI6_RUTAS_NEXT`:

- **UX-PAR-01 — se reproduce.** `GET /resultados/1/` respondía 404 con `<html id="__next_error__">` y el `body` vacío; el contenido ("Página inexistente") lo dibujaba recién el cliente, de modo que sin scripts la página quedaba en blanco. La causa es de Next.js 16.4.6, no de la página: cuando un `notFound()` lanzado al dibujar una página llega al armazón del documento (sin `Suspense` que lo contenga), `app-render` responde con el documento de error y deja el contenido al cliente. Se probó con una página mínima que solo llama a `notFound()` (mismo resultado), sin el `Suspense` del layout raíz y sin `experimental.authInterrupts` (mismo resultado); una ruta que no coincide con ninguna página sí se dibuja completa. Afecta también a `notFound()` de Administración (por ejemplo, `/administracion/concursos/1/`), fuera de AC-1.5.
  **Corrección (T025)**: como ya hace `proxy.ts` con "Sin permisos" ([003]), el proxy consulta `GET /api/v1/sorteos/{numero}/` en el detalle público y, si Django responde 404 (o el número no es numérico), reescribe con estado 404 a `app/acceso/no-encontrada/` (mismo contenido que `app/not-found.tsx`). Verificado: `/resultados/1/` y `/resultados/abc/` → 404 con el `h1` "Página inexistente" en el HTML; `/resultados/3319/` → 200.
- **UX-PAR-03 — no se reproduce.** Sin scripts, el botón "Abrir calendario" lleva `solo-con-scripts` (oculto) y "Agregar" se dibuja con `hidden`, como en Django. Lo que vio la auditoría era propio de `next dev` (sin hidratación). Lo cubre el caso AC-1.7 de `005-hu01-correcciones.spec.ts`, en verde en las dos interfaces.

## Cierre de HU-01 y HU-02 (30/11/2026)

**E2E**: `005-hu01-correcciones.spec.ts` y `005-hu02-sistema.spec.ts` en verde contra Django directo (57 pasan) y contra Next.js de producción detrás de Caddy con `E2E_CONVIVENCIA=1` y `compararConDjango` (61 pasan); el resto de los casos se omiten por proyecto. Suite completa contra Django: en verde después de corregir las 9 fallas que dejó a la vista HU-01 (nombre de las tarjetas de Administración con `wcag21a`; navegación y tabla de extracciones con el texto al 200 %). Suite completa contra Next.js: 8 fallas en recorridos de convivencia que HU-01 y HU-02 no tocan (`004-hu01-cargar`: `page.goBack()` después de confirmar la carga; `004-hu05-trazabilidad`: descarga con 404; `hu14-convivencia`: "Volver al formulario"; un caso de AC-1.4 en `movimiento-reducido`, que pasa en los otros cuatro proyectos) — **resueltas el 03/12/2026**: la descarga con 404 era un defecto de [004] (el patrón de `infra/Caddyfile` para los archivos no llevaba la barra final y nunca coincidía); "Volver al formulario" fallaba porque el Django de prueba se había iniciado sin `QUINI6_RUTAS_NEXT`; las demás eran de los guiones (historial del navegador y solicitudes en curso al borrar las cookies).

**JavaScript** (`npm run lhci`, mismo entorno que la línea base): `/resultados/` 173,5 kB (+0,9), `/estadisticas/` 177,8 (+0,9), `/mis-jugadas/` 171,6 (+0,8), `/administracion/extracciones/` 193,0 (+1,0). El aumento es `IndicadorNavegacion` con su escucha compartido (en todas las pantallas); `AvisoCambios` todavía no se usa. Ninguna pantalla supera [003] R-24.

**Auditoría `web-design-guidelines`** (US1 y US2): sin hallazgos abiertos. Hallazgos previos asignados a historias posteriores: "Cancelar" como enlace de texto y error sin icono en Premios (US4), textos literales en Premios y Registrar jugada (T083), `.estado` como alias (T117), `th` en peso 600 (HU-09, T162).

## HU-09 — Capturas finales comparadas con T003 (T165, 03/12/2026)

`npm run capturas -w e2e` en las dos interfaces: `e2e/capturas/2026-12-03-django/` y `2026-12-03-next/` (40 estados × 360/768/1280 px × claro/oscuro, 240 capturas cada una). Las capturas usan la opción "Según el dispositivo", con el dispositivo en claro y en oscuro; los temas elegidos a mano los comprueba `hu12-tema.spec.ts`.

"Antes" = línea base de Django (T003). Altos en píxeles, tema claro. "Bloque 360" = ruta + "Volver" + título a 360 px.

| # | Estado | Antes 360 | Django 360 | Next 360 | Antes 1280 | Django 1280 | Next 1280 | Bloque antes | Bloque Django | Bloque Next |
|--:|--------|----------:|-----------:|---------:|-----------:|------------:|----------:|-------------:|--------------:|------------:|
| 1 | `resultados` | 30.107 | 4.351 | 4.351 | 7.402 | 2.479 | 2.479 | — | — | — |
| 2 | `buscar-con-coincidencia` | 2.381 | 2.209 | 2.209 | 1.960 | 1.804 | 1.804 | — | — | — |
| 3 | `buscar-sin-coincidencia` | 1.232 | 1.216 | 1.216 | 938 | 898 | 898 | — | — | — |
| 4 | `detalle-sorteo` | 2.381 | 2.209 | 2.209 | 1.960 | 1.804 | 1.804 | — | — | — |
| 5 | `estadisticas` | 3.554 | 4.163 | 4.163 | 3.299 | 3.306 | 3.306 | — | — | — |
| 6 | `estadisticas-numero` | 3.642 | 4.251 | 4.251 | 3.363 | 3.370 | 3.370 | — | — | — |
| 7 | `ingresar` | 824 | 830 | 830 | 800 | 800 | 800 | — | — | — |
| 8 | `crear-cuenta` | 906 | 912 | 912 | 800 | 800 | 800 | — | — | — |
| 9 | `404` | 1.510 | 1.510 | 1.492 | 886 | 886 | 886 | — | — | — |
| 10 | `404-sorteo` | 814 | 814 | 814 | 800 | 800 | 800 | — | — | — |
| 11 | `403` | 814 | 814 | 814 | 800 | 800 | 800 | — | — | — |
| 12 | `mis-jugadas` | 1.970 | 1.804 | 1.804 | 850 | 903 | 903 | — | — | — |
| 13 | `registrar-jugada` | 1.728 | 1.768 | 1.768 | 1.319 | 1.303 | 1.304 | — | — | — |
| 14 | `detalle-jugada` | 1.685 | 1.609 | 1.609 | 1.024 | 955 | 955 | — | — | — |
| 15 | `editar-jugada` | 1.749 | 1.789 | 1.788 | 1.340 | 1.324 | 1.324 | — | — | — |
| 16 | `eliminar-jugada` | 814 | 852 | 852 | 800 | 800 | 800 | — | — | — |
| 17 | `mis-jugadas-vacia` | 814 | 814 | 814 | 800 | 800 | 800 | — | — | — |
| 18 | `administracion` | 814 | 844 | 844 | 800 | 800 | 800 | 76 | 70 | 70 |
| 19 | `sorteos` | 27.393 | 9.999 | 9.999 | 10.975 | 3.691 | 3.691 | 76 | 122 | 122 |
| 20 | `sorteos-filtrado` | 2.594 | 1.344 | 1.344 | 1.326 | 1.026 | 1.026 | 76 | 122 | 122 |
| 21 | `sorteos-error` | 28.165 | 10.846 | 10.846 | 11.241 | 3.717 | 3.717 | 76 | 122 | 122 |
| 22 | `sorteos-menu` | 27.393 | 9.999 | 9.999 | 10.975 | 3.691 | 3.691 | 76 | 122 | 122 |
| 23 | `panel-publicado` | 3.579 | 3.032 | 3.032 | 3.173 | 2.620 | 2.620 | 160 | 122 | 122 |
| 24 | `panel-borrador` | 3.656 | 3.463 | 3.463 | 3.146 | 2.735 | 2.735 | 160 | 122 | 122 |
| 25 | `numeros` | 1.363 | 1.321 | 1.321 | 1.115 | 982 | 982 | 264 | 199 | 199 |
| 26 | `premios` | 2.982 | 2.415 | 2.415 | 1.697 | 1.129 | 1.129 | 264 | 161 | 161 |
| 27 | `publicar` | 1.128 | 1.060 | 1.060 | 920 | 880 | 880 | 240 | 205 | 205 |
| 28 | `modificar` | 1.223 | 1.185 | 1.185 | 990 | 981 | 981 | 200 | 122 | 122 |
| 29 | `historial` | 814 | 814 | 814 | 800 | 800 | 800 | 200 | 161 | 161 |
| 30 | `eliminar-sorteo` | 1.198 | 1.253 | 1.253 | 930 | 1.013 | 1.013 | 176 | 173 | 173 |
| 31 | `cargar-a-mano` | 1.137 | 1.139 | 1.139 | 1.016 | 1.007 | 1.007 | 160 | 122 | 122 |
| 32 | `cargar-sorteo` | 1.316 | 1.402 | 1.402 | 957 | 1.106 | 1.106 | 100 | 122 | 122 |
| 33 | `extracciones` | 6.656 | 4.153 | 4.153 | 2.172 | 2.131 | 2.131 | 200 | 122 | 122 |
| 34 | `extracciones-filtrado` | 6.656 | 4.153 | 4.153 | 2.172 | 2.131 | 2.131 | 200 | 122 | 122 |
| 35 | `extraccion` | 892 | 851 | 851 | 800 | 800 | 800 | 200 | 161 | 161 |
| 36 | `extraccion-sorteo` | 2.281 | 1.976 | 1.976 | 1.744 | 1.454 | 1.454 | 184 | 122 | 122 |
| 37 | `eliminar-extraccion` | 6.656 | 945 | 945 | 2.172 | 800 | 800 | 200 | 173 | 173 |
| 38 | `permisos` | 1.355 | 1.287 | 1.287 | 1.133 | 1.171 | 1.171 | 76 | 122 | 122 |
| 39 | `quitar-permiso` | 842 | 892 | 892 | 800 | 800 | 800 | 180 | 205 | 205 |
| 40 | `sorteo-inexistente-admin` | 814 | 814 | 1.153 | 800 | 800 | 800 | 76 | 78 | 78 |

**Diferencias revisadas**

- **SC-003** (`sorteos`, 50 por página): 9.999 px a 360 y 3.691 px a 1280 en las dos interfaces (metas: 12.000 y 4.000).
- **SC-007**: los 40 estados tienen el mismo título, los mismos encabezados y los mismos botones en las dos interfaces, en los tres anchos y los dos temas.
- **SC-002**: sin desplazamiento horizontal. Las dos excepciones no son de la aplicación: `404` es la página técnica de Django (`QUINI6_DEBUG=1`) y `sorteos-menu` a 1280 px en Django es efecto de la captura de página completa (medido sin ella, el menú queda dentro de la pantalla).
- **Páginas más altas que antes**: Estadísticas a 360 px (+609) por el gráfico horizontal con rótulos legibles (AC-7.5); Cargar sorteo a 1280 px (+149) por el área del selector de archivos (AC-4.3); las confirmaciones de eliminar sorteo y quitar permiso, por su composición común (AC-3.1).
- **AC-8.3**: el bloque de encabezado bajó en todas las pantallas que ya mostraban ruta, "Volver" y título (panel del sorteo: de 160 a 122 px). **Subió** en las que antes no tenían "Volver": Administrar sorteos y Administrar permisos (76 → 122), Cargar sorteo (100 → 122) y Quitar permiso (180 → 205). FR-021 exige "Volver" en todas.

**JavaScript (SC-009)**, `npm run lhci -- --base http://localhost:8088 --ingreso http://127.0.0.1:8001`, kB comprimidos (límite de las privadas: 200):

| Pantalla | T003 | Final |
|----------|-----:|------:|
| `/resultados/` (pública) | 172,6 | 173,7 |
| `/estadisticas/` (pública) | 176,9 | 178,1 |
| `/mis-jugadas/` | 170,8 | 171,8 |
| `/mis-jugadas/nueva/` | — | 177,2 |
| `/administracion/` | — | 171,8 |
| `/administracion/concursos/` | — | 176,3 |
| Números de una modalidad | — | 179,0 |
| Premios de una modalidad | — | 179,0 |
| `/administracion/extracciones/` | 192,0 | 193,2 |

LCP entre 1.633 y 2.062 ms; CLS 0,000 (0,009 en `/mis-jugadas/nueva/`).

**NFR-007** (1.000 sorteos, límite 2 s): `/administracion/` carga en 95 a 227 ms en Django y en 175 a 387 ms en Next.js; `/administracion/concursos/`, en 162 a 247 ms y en 396 a 461 ms.
