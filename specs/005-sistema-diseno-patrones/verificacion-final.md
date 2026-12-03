# Verificación final — spec 005 (T174, T175)

**Fecha**: 03/12/2026 · **Rama**: `005-sistema-diseno-patrones` · **Entorno**: Windows 11, SQLite (pruebas y E2E), Django 5.2, Next.js 16 (compilación de producción) detrás de Caddy (`quini6-proxy-e2e`, puerto 8088, todas las rutas en Next.js).

## 1. Suites (T174)

| Suite | Resultado |
|-------|-----------|
| `pytest` (unitarias, integración, API) | 2.769 pasan, 60 omitidas |
| `ruff check .` | limpio |
| `npm run test -w ui` (contraste y `theme-color`) | 73 pasan |
| `lint` / `typecheck` / `test` en `frontend/` | limpio / limpio / 172 pasan |
| `npm run build -w frontend` y Storybook | compilan |
| E2E contra **Next.js**, todos los guiones | 712 pasan, 213 omitidos, 0 fallas |
| E2E contra **Next.js**, guiones de 005 repetidos tras los últimos cambios | 394 pasan, 46 omitidos (42 fallaron en la primera pasada porque faltaba `E2E_DJANGO_URL`; repetidos con ella, pasan) |
| E2E contra **Django**, todos los guiones | 653 pasan, 244 omitidos y 23 fallas de los guiones o del entorno; corregidas y repetidos los guiones afectados, pasan todos |

La suite completa contra Django **no se volvió a correr entera** después de esas correcciones: se repitieron los guiones afectados.

Notas del entorno: el 8080 lo ocupa otro proyecto, por eso el enrutador de pruebas usa el 8088. Contra Next.js hacen falta `E2E_CONVIVENCIA=1`, `E2E_DJANGO_URL=http://localhost:8001` (Django directo) y `E2E_RUTAS_NEXT`, y Django iniciado con `QUINI6_RUTAS_NEXT`; contra Django solo, sin esa variable.

## 2. Criterios de éxito (T175)

| Criterio | Evidencia | Resultado |
|----------|-----------|-----------|
| SC-001 (premios: cada campo bajo su encabezado) | `005-hu01-correcciones.spec.ts` AC-1.1 en las dos interfaces | ✅ automático; la prueba con una persona sin lector queda para el responsable |
| SC-002 (sin palabras partidas) | `palabrasSinPartir` en `005-hu01-correcciones.spec.ts` (768 a 1440 px) | ✅ |
| SC-003 (alto de "Administrar sorteos" con 50 sorteos) | `005-hu05-listados.spec.ts` AC-5.10: ≤ 4.000 px a 1280 y ≤ 12.000 px a 360 | ✅ 3.691 y 9.999 px en las dos interfaces |
| SC-004 (un principal; una composición de filtros y de confirmación) | `principalesVisibles` en los guiones de HU-03 a HU-07; `005-hu03-confirmaciones.spec.ts`; `005-hu06-detalles.spec.ts` AC-6.2 | ✅ |
| SC-005 (axe sin incidencias críticas ni graves; sin desplazamiento a 360 px) | `sinIncidenciasGraves` y `sinDesplazamientoHorizontal` en todos los guiones de 005, incluido oscuro | ✅ |
| SC-006 (controles ≥ 44 px a 360 px) | `objetivosMinimos` en `005-hu01`/`005-hu04` | ✅ |
| SC-007 (paridad de título, encabezados y botones) | `firmaPantalla` en los guiones de 005 contra Next.js con `E2E_CONVIVENCIA` | ✅ (la única diferencia, un espacio entre insignias del panel, se corrigió en las dos interfaces) |
| SC-008 (pares de color AA) | `ui/tokens.test.ts` (73 casos) y `tests/unit/test_tema.py` | ✅ |
| SC-009 (presupuesto de JS, `npm run lhci`) | `linea-base.md` § "HU-09": privadas entre 171,8 y 193,2 kB (límite 200); públicas, 1,1 y 1,2 kB más que en T003 | ✅ |
| SC-010, SC-011 (pruebas con personas) | — | Se miden después del cierre (no condicionan la feature) |

## 3. Auditoría `web-design-guidelines` (T176 y cierres de historia)

**Fecha**: 03/12/2026 · **Reglas**: `references/command.md`, snapshot `434b7f9` · **Alcance**: los archivos de interfaz que cambiaron respecto de `main` en `templates/`, `ui/`, `frontend/src/` y `static/js/`. Las reglas que se detectan por patrón (`transition: all`, foco, `<img>`, `onPaste`, `autoFocus`, formatos fijos, movimiento) se buscaron en todos. Las plantillas, `ui/*.css`, los componentes y los formularios se leyeron; las páginas de Next.js que repiten el marcado de una plantilla ya leída se revisaron por muestreo.

### Hallazgos corregidos

| Historia | Hallazgo | Corrección |
|----------|----------|------------|
| US9 (T161) | `ui/dominio.css`: los campos tenían el radio de píldora de los botones (debían conservar `radius-control`) | `var(--radius-control)`; caso nuevo en `005-hu09-renovacion.spec.ts` |
| US9 (AC-9.7) | Títulos fuera de la escala de 32/24/18 px: Ingresar, Crear cuenta, Estadísticas, publicación en lote, estado vacío y tarjetas de Administración | Tamaños de la escala en las dos interfaces |
| US5 (AC-5.7) | `filtros.tsx`: la clase de error quedaba pegada a otra (`gap-1.5campo--error`) y el campo no se marcaba | `cn()`; `filtros.test.tsx` lo comprueba |
| US4 (AC-4.2) | Premios: el error de una celda no llevaba icono ni estaba asociado a su campo | `aria-describedby`, `aria-invalid` e icono en las dos interfaces; `test_t084_…` |
| US4 | Registrar jugada y modalidades del sorteo: errores sin icono | Icono en las dos interfaces |
| US4 (AC-4.7) | `AvisoCambios`: sin conexión, el envío que no salía apagaba el aviso de cambios sin guardar | Solo se apaga si hay conexión; `aviso-cambios.test.tsx` |
| US8 | `base.html`: "Cargando…" literal | `{% msg "gral.cargando" %}` |

### Pautas que no se aplican

- Las cuatro de `ui/patrones.md` § 8 (Title Case, `autoFocus` en "Cancelar", "·" y flechas).
- `overscroll-behavior: none` en `<html>`: anularía el gesto del navegador para volver atrás; los diálogos ya contienen su desplazamiento.
- Transición de `width` en `.barra-avance`: el relleno de un `<progress>` nativo no admite `transform`.
- `env(safe-area-inset-*)`: ninguna página usa `viewport-fit=cover`.
- `Intl.*` para fechas e importes: los formatos es-AR siguen `contracts/formatos.md` de [003].

### Observación sin corregir

Si el servidor **rechaza** un formulario con `AvisoCambios`, la persona puede salir sin que se le pregunte hasta que vuelva a escribir: el envío apaga el aviso (AC-4.7 no define este caso).

## 4. Defectos encontrados en las capturas y los guiones finales (corregidos)

| Dónde | Defecto | Corrección |
|-------|---------|------------|
| Enrutador ([004]) | Descargar el archivo original de una carga respondía 404 detrás de Caddy | Barra final en el patrón de `infra/Caddyfile` |
| Resultados (AC-7.6) | El próximo sorteo iba antes que el último publicado | Orden corregido en las dos interfaces |
| Listados (RN-03) | El botón "Filtros (n)" se veía en escritorio | Oculto desde 768 px, con su caso en `005-hu05` |
| Registrar jugada (AC-4.6) | La ayuda del costo decía "1500,50" | "1.500,50", desde el catálogo |
| Confirmaciones (AC-8.3) | El encabezado de Eliminar sorteo era más alto que antes (181 px contra 176) | Margen de 16 px: 173 px |
| Varias | Separaciones desiguales entre bloques, cifras partidas en dos líneas y ⋮ de Permisos fuera de lugar a 360 px | `ui/dominio.css` y plantillas |
| Guiones | T131 estaba marcada sin comprobar AC-8.3 ni la subida de 5.000.000 bytes; faltaban también sombras, bolilla grande en la comparación, tarjetas iguales y foco tras paginar; AC-6.7 podía pasar sin datos | Casos agregados en `005-hu05`, `hu06`, `hu08`, `hu09`, `hu10` y `hu11` |

## 5. Observaciones sin corregir

- **Bolillas a 360 px**: en "Últimos resultados" la sexta bolilla pasa a otra línea. El tamaño (3 rem) es el del patrón aprobado; cambiarlo requiere aprobación (Constitución X).
- **AC-8.3 en pantallas que no tenían "Volver"**: el bloque de encabezado es más alto que antes, porque FR-021 agrega "Volver" (medidas en `linea-base.md`).
- **"El sorteo ya no existe" en Next.js a 360 px** (`/administracion/concursos/‹inexistente›/`): muestra el menú desplegado y "Guardar tema". Es la limitación de `notFound()` descrita en R-19, fuera de AC-1.5.
- La de `AvisoCambios` ante un formulario rechazado (§ 3).

## 6. Pendientes

- **T177**: revisión con NVDA (Firefox y Chrome), a cargo del responsable. Incluye el foco al cambiar de página en "Todos los sorteos" (decisión 7 de `ui/patrones.md`, T144).
- **Escenarios manuales del quickstart § 4**: los cubren los guiones E2E y las capturas; **no se recorrieron a mano**. Quedan para una persona los que necesitan dispositivos: control por voz (1.9) y la tipografía en Android e iOS (9.6).
- **SC-010 y SC-011**: pruebas con personas, después del cierre (no condicionan la feature).
