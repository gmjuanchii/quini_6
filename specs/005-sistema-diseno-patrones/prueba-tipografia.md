# Prueba visual de tipografía (spec 005, AC-9.9, R-17, T166)

**Estado**: **decidida el 02/12/2026** — puerta T167 (P-10): *Atkinson Hyperlegible Next*.
**Fecha de la prueba**: 02/12/2026.
**Candidata**: *Atkinson Hyperlegible Next* (Braille Institute, licencia SIL OFL 1.1), `woff2` variable del subconjunto latino servido por Google Fonts (v7).
**Alternativa**: la fuente del sistema (hoy en Windows, Segoe UI; en Android, Roboto; en macOS e iOS, SF).

La candidata se cargó **solo dentro de la prueba** (`page.route` sirvió el archivo desde una carpeta fuera del repositorio y un `@font-face` temporal la aplicó a toda la página); el repositorio no la incluye. Capturas tomadas contra Django con los datos de `preparar_e2e`, después de la renovación visual de HU-09 (T157 a T164).

## 1. Criterios de R-17 § 1

| Criterio | Sistema | Candidata | Cómo se comprobó |
|----------|---------|-----------|------------------|
| Licencia OFL | — (no se distribuye) | ✅ SIL OFL 1.1 | Ficha de la fuente |
| `woff2` latino ≤ 60 kB por estilo | — (0 kB) | ✅ **34 kB en total**: un solo archivo variable cubre 400 y 600 (y todos los pesos intermedios) | Tamaño del archivo descargado |
| Cifras tabulares (`tnum`) | ✅ "111111" y "000000" miden 51,75 px | ✅ miden 60,69 px | Medición en el navegador con `font-variant-numeric: tabular-nums` a 16 px |
| `0` distinguible de `O` | ⚠️ se distinguen por la forma, sin marca | ✅ cero con barra | Muestra "0O 1lI 8B" a 14 px (§ 2) |
| `1`, `l` e `I` distinguibles | ❌ `l` e `I` iguales en Segoe UI | ✅ los tres distintos | Misma muestra |
| Glifos `ñ ¿ ¡ º ª` | ✅ | ✅ (en el subconjunto latino, U+0000–00FF) | Misma muestra |
| Lectura a 14 px | ✅ | ✅ algo más ancha (+17 % en cifras) | Capturas de premios y navegación |

## 2. Muestra a 14 px ("0O 1lI 8B — ñ ¿ ¡ º ª — N.º 3320 · $ 1.500,50")

| | Sistema | Candidata |
|---|---|---|
| 1280 px, claro | ![](prueba-tipografia/muestra-1280-claro-sistema.png) | ![](prueba-tipografia/muestra-1280-claro-candidata.png) |
| 1280 px, oscuro | ![](prueba-tipografia/muestra-1280-oscuro-sistema.png) | ![](prueba-tipografia/muestra-1280-oscuro-candidata.png) |
| 360 px, claro | ![](prueba-tipografia/muestra-360-claro-sistema.png) | ![](prueba-tipografia/muestra-360-claro-candidata.png) |

## 3. Bolillas (Resultados, "Últimos resultados")

| | Sistema | Candidata |
|---|---|---|
| 1280 px, claro | ![](prueba-tipografia/bolillas-1280-claro-sistema.png) | ![](prueba-tipografia/bolillas-1280-claro-candidata.png) |
| 1280 px, oscuro | ![](prueba-tipografia/bolillas-1280-oscuro-sistema.png) | ![](prueba-tipografia/bolillas-1280-oscuro-candidata.png) |
| 360 px, claro | ![](prueba-tipografia/bolillas-360-claro-sistema.png) | ![](prueba-tipografia/bolillas-360-claro-candidata.png) |

## 4. Tabla de premios (detalle de sorteo)

| | Sistema | Candidata |
|---|---|---|
| 1280 px, claro | ![](prueba-tipografia/premios-1280-claro-sistema.png) | ![](prueba-tipografia/premios-1280-claro-candidata.png) |
| 1280 px, oscuro | ![](prueba-tipografia/premios-1280-oscuro-sistema.png) | ![](prueba-tipografia/premios-1280-oscuro-candidata.png) |
| 360 px, claro | ![](prueba-tipografia/premios-360-claro-sistema.png) | ![](prueba-tipografia/premios-360-claro-candidata.png) |

## 5. Navegación (encabezado global)

| | Sistema | Candidata |
|---|---|---|
| 1280 px, claro | ![](prueba-tipografia/navegacion-1280-claro-sistema.png) | ![](prueba-tipografia/navegacion-1280-claro-candidata.png) |
| 1280 px, oscuro | ![](prueba-tipografia/navegacion-1280-oscuro-sistema.png) | ![](prueba-tipografia/navegacion-1280-oscuro-candidata.png) |
| 360 px, claro | ![](prueba-tipografia/navegacion-360-claro-sistema.png) | ![](prueba-tipografia/navegacion-360-claro-candidata.png) |

## 6. Qué implica cada opción

- **Fuente propia** (T168, T169): `ui/fuentes/` con el `woff2` (34 kB) y su licencia; un `@font-face` con `font-display: swap` y una reserva con métricas ajustadas; `preload` solo del archivo normal en Django y Next.js (nunca `next/font`); prueba con la fuente bloqueada (CLS ≤ 0,1) y `npm run lhci` con la medición aparte (NFR-005). Las cifras son ~17 % más anchas: hay que revisar a 360 px que las tablas y las bolillas sigan sin desplazamiento horizontal.
- **Fuente del sistema** (T170): no se agrega nada; la decisión se registra en `CLAUDE.md` (T181).

## 7. Decisión (T167)

**Atkinson Hyperlegible Next**, elegida por el responsable el 02/12/2026 en `/speckit-implement` con este documento: cumple todos los criterios de R-17 y distingue `0/O` y `1/l/I`, el riesgo de una aplicación de números de dos cifras. Se implementa con T168 y T169.
