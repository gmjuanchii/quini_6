# Contrato de tokens — enmienda de [003] para la spec 005 (HU-09)

**Plan**: [../plan.md](../plan.md) | **Base**: [003] [tokens.md](../../003-modernizacion-ui-ux/contracts/tokens.md) (estructura, nombres y lo que no se nombra aquí, sin cambios) | **Valores**: spec RN-11, [dirección visual](../../../docs/diseno/direccion-visual-2026-11-30.md) § 6 a § 8 (aprobada en P-15) | **Research**: R-16, R-17

**Fuente de verdad**: no hay un archivo de Figma vigente ([003] P-02, spec "Supuestos"): `ui/tokens.css` es el único lugar donde existen estos valores. Se aplican en la **Etapa 5 (HU-09)**; hasta entonces rigen los de [003]. Los tres bloques de `ui/tokens.css` (claro, oscuro elegido, oscuro del dispositivo) se actualizan juntos y `ui/tokens.test.ts` verifica que los dos oscuros sean idénticos.

Contraste calculado el 30/11/2026 con la fórmula de luminancia relativa de WCAG 2.2; `ui/tokens.test.ts` lo recalcula desde `ui/tokens.css` (SC-008). Umbrales: texto ≥ 4,5:1; iconos, bordes de campos y foco ≥ 3:1.

## 1. Tema claro (neutros cálidos)

| Token | [003] | **005** | Contraste sobre `surface` / `background` / `muted` | Cumple |
|-------|-------|---------|------------------------------------------------------|:------:|
| `background` | `#F3F4F6` | **`#FAFAF9`** | — | — |
| `surface` | `#FFFFFF` | `#FFFFFF` | — | — |
| `muted` (cursor, fondos apagados) | `#E5E7EB` | **`#F0EFED`** | — | — |
| `foreground` | `#1F2937` | **`#1C1917`** | 17,49 / 16,74 / 15,22 | ✅ |
| `muted-foreground` | `#4B5563` | **`#57534E`** | 7,63 / 7,30 / 6,64 | ✅ |
| `border` (decorativo) | `#D1D5DB` | **`#E4E2DE`** | — (no informativo) | — |
| `border-input` (campos y casillas de la grilla, AC-4.5) | `#6B7280` | **`#78716C`** | 4,80 / 4,59 / 4,17 | ✅ (≥ 3:1) |
| `primary`, `primary-solid` | `#1E40AF` | sin cambio | 8,72 / 8,35 / 7,59; blanco sobre el botón 8,72 | ✅ |
| `primary-hover` | `#1E3A8A` | sin cambio | — | ✅ |
| `ring` | `#1E40AF` | sin cambio | 8,72 / 8,35 | ✅ |
| `accent-text` / `accent-icon` | `#C2410C` / `#EA580C` | sin cambio | 5,18 / 4,96 · 3,56 / 3,41 | ✅ |
| `success-text` / `success-icon` | `#047857` / `#059669` | sin cambio | 5,48 / 5,25 · 3,77 / 3,61 | ✅ |
| `danger-text` / `danger-icon` | `#B91C1C` / `#EF4444` | sin cambio | 6,47 / 6,19 · 3,76 / 3,60 | ✅ |
| `warning-text` | `#B45309` | sin cambio | 5,02 / 4,81 (sobre `muted` 4,37: **no se usa sobre `muted`**) | ✅ |
| `neutral-soft` / `neutral-on-soft` | `#E5E7EB` / `#374151` | **`#ECEBE8` / `#44403C`** | 8,62 | ✅ |
| `success`, `warning`, `danger`, `info` `-soft` / `-on-soft` | — | sin cambio | 6,78 / 6,37 / 6,80 / 7,15 | ✅ |
| `shadow-1` | `0 1px 2px rgb(0 0 0 / .06)` | **`0 0 0 1px var(--q-border)`** | — | — |
| `shadow-2` (solo lo que flota) | `0 4px 12px rgb(0 0 0 / .08)` | **`0 0 0 1px var(--q-border), 0 8px 24px rgb(28 25 23 / .08)`** | — | — |

## 2. Tema oscuro (grafito neutro)

| Token | [003] | **005** | Contraste sobre `surface` / `background` / `muted` | Cumple |
|-------|-------|---------|------------------------------------------------------|:------:|
| `background` | `#0F172A` | **`#161616`** | — | — |
| `surface` | `#1E293B` | **`#1D1D1D`** | — | — |
| `muted` | `#334155` | **`#282828`** | — | — |
| `foreground` | `#F3F4F6` | **`#EDEDED`** | 14,40 / 15,46 / 12,59 | ✅ |
| `muted-foreground` | `#94A3B8` | **`#A3A3A3`** | 6,68 / 7,17 / 5,84 | ✅ |
| `border` | `#334155` | **`#2E2E2E`** | — (decorativo) | — |
| `border-input` | `#94A3B8` | **`#8A8A8A`** | 4,88 / 5,24 / 4,27 | ✅ (≥ 3:1) |
| `primary` (texto y enlaces) | `#93C5FD` | sin cambio | 9,35 / 10,04 / 8,18 | ✅ |
| `primary-solid` / `primary-foreground` | `#60A5FA` / `#0F172A` | **`#2563EB` / `#FFFFFF`** | texto sobre el botón 5,17; el botón contra el fondo 3,50 y contra `surface` 3,26 (≥ 3:1) | ✅ |
| `primary-hover` | `#93C5FD` | **`#1D4ED8`** | blanco sobre el botón 6,70 | ✅ |
| `ring` | `#93C5FD` | sin cambio | 9,35 / 10,04 (el anillo se dibuja a 2 px del botón, sobre el fondo) | ✅ |
| `accent-text` / `accent-icon` | `#FDBA74` / `#FB923C` | sin cambio | 10,00 / 10,73 · 7,45 / 8,00 | ✅ |
| `success-text` / `success-icon` | `#6EE7B7` / `#34D399` | sin cambio | 11,06 · 8,77 | ✅ |
| `danger-text` / `danger-icon` | `#FCA5A5` / `#F87171` | sin cambio | 8,88 · 6,09 | ✅ |
| `destructive` / `destructive-foreground` | `#F87171` / `#0F172A` | sin cambio | 6,45 | ✅ |
| `warning-text` / `warning-icon` | `#FCD34D` / `#FBBF24` | sin cambio | 11,69 | ✅ |
| `neutral-soft` / `neutral-on-soft` | `#374151` / `#E5E7EB` | **`#2E2E2E` / `#E5E5E5`** | 10,78 | ✅ |
| `success`, `warning`, `danger`, `info` `-soft` / `-on-soft` | — | sin cambio | 7,58 / 7,28 / 6,93 / 7,29 | ✅ |
| `shadow-1` / `shadow-2` | anillo `#334155` | **anillo `#2E2E2E`** (+ `0 8px 24px rgb(0 0 0 / .4)` en `shadow-2`) | — | — |

### Pares adicionales (checklist `diseno-ui.md`, 30/11/2026)

| Par | Claro | Oscuro | Cumple |
|-----|-------|--------|:------:|
| Icono de insignia sobre su fondo suave (el icono toma `currentColor` = `*-on-soft`, el mismo valor que el texto) | ≥ 6,37 | ≥ 6,93 | ✅ (≥ 3:1) |
| `ring` sobre `muted` | 7,59 | 8,18 | ✅ |
| `border-input` sobre `background` (borde de la sección actual de la navegación, AC-9.5) | 4,59 | 5,24 | ✅ (≥ 3:1) |
| `border` (decorativo) sobre `background`: separación de las tarjetas | 1,24 | 1,33 | — decorativo, aceptado (spec, Clarifications `/speckit-checklist`) |
| `surface` sobre `background` | 1,04 | 1,07 | — decorativo |

`warning-text` nunca se usa sobre `muted` (4,37:1 en claro); las filas cuyo enlace es solo el primer dato no cambian de fondo con el cursor (patrones § 4.4).

## 3. Tokens no cromáticos

| Token | [003] | **005** | Uso |
|-------|-------|---------|-----|
| Radio de botones | `radius-control` 8 px | **`rounded-full`** (píldora) en `boton.base` de `ui/variantes.json` | AC-9.3 |
| `radius-control` | 8 px | sin cambio (campos) | |
| `radius-card` | 12 px | sin cambio | |
| `radius-badge` | — | **6 px (`0.375rem`)**, nuevo | Insignias (AC-9.3) |
| `container-confirmacion` | — | **32 rem**, nuevo | Confirmaciones (RN-09) — se agrega en HU-02 |
| `container-datos` | — | **32 rem**, nuevo | Tabla de frecuencias (AC-7.4) — se agrega en HU-02 |
| Títulos | 700–800 (base) | `h1` 32 px, `h2` 24 px, `h3` de tarjeta 18 px; **peso 600**; interletraje **−0,02 em** en `h1` y `h2`; `text-wrap: balance` (este último en HU-02) | AC-9.7, AC-2.6 |
| Rótulos de tabla y de datos | negrita | 14 px, peso 500, `muted-foreground` | AC-9.6 |
| `font-sans` | Pila del sistema | **Pendiente de la prueba visual** (R-17); si se elige la propia: `"‹Familia›", "‹Familia› reserva", ui-sans-serif, system-ui, sans-serif`, ≤ 120 kB en total (hasta dos `woff2` de ≤ 60 kB; precarga solo del normal), CLS ≤ 0,1 si no carga | AC-9.9, NFR-005 |

## 4. `theme-color` (AC-2.7, HU-02)

| Tema | Valor (= `background` del tema) |
|------|----------------------------------|
| Claro | `#F3F4F6` hasta HU-09, después `#FAFAF9` |
| Oscuro | `#0F172A` hasta HU-09, después `#161616` |

Viven en `quini6/tema.py` y `frontend/src/lib/tema.ts`; `ui/tokens.test.ts` y `tests/unit/test_tema.py` verifican que coincidan con `--q-background` (R-16).

## 5. Lo que no cambia

El azul de acción claro `#1E40AF`, el naranja de acento, los colores de estado, los altos de control, la escala tipográfica (12/14/16/18/24/32), el espaciado de 4 px, las duraciones y "reducir movimiento" ([003] § 3 y § 4), y la forma de la bolilla ([003] RN-08).
