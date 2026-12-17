# Propuesta de patrón — Simulación

**Estado**: **aprobado por el responsable el 13/12/2026** (T002: § 1, § 2 y § 3 con el ajuste de § 3.2; antes, propuesta a aprobar antes de implementar la interfaz, según CLAUDE.md: "si un elemento no encaja en ningún patrón, proponer el patrón y esperar su aprobación"; spec NFR-006). Al aprobarse, § 1 pasa a [`ui/patrones.md`](../../../ui/patrones.md) como § 5.6 y la pantalla entra al inventario (§ 7) como "34 · Simulación · Composición propia § 5.6 · [006] HU-01 a HU-05".

**Research**: R-08, R-10. **Decisiones del responsable que la fijan**: un único formulario con un único principal "Simular" (D-03); seis campos numéricos (Clarifications, `/speckit-clarify`).

---

## 1. Composición "Simulación" (`/simulacion/`)

Consulta con parámetros, no un listado con filtros: la combinación es obligatoria y "Simular" es el **único botón principal** de la pantalla (RN-01 de patrones). Columna de lectura pública de 48 rem (§ "Medidas comunes"), en las dos interfaces con el mismo marcado, rol y nombre accesible.

Orden:

1. **`PageHeader`**: `h1` "Simulación" y la bajada (`sim.bajada`). Sin ruta de navegación (pantalla pública de primer nivel).
2. **Leyenda** (`sim.leyenda`) como `Callout` informativo, siempre visible, también sin consulta (AC-1.6, AC-1.10).
3. **Formulario** (`method="get"`, `action="/simulacion/"`, `novalidate`), en tarjeta:
   - Resumen de errores arriba (`role="alert"`, `sim.errores_resumen` + un enlace por campo con error), como el patrón Formulario (§ 3.3), solo si hay errores.
   - **`fieldset` "Combinación"** (leyenda `sim.combinacion`, ayuda `sim.ayuda_combinacion`) con la **rejilla de 6** del patrón Formulario (§ 3.3, "Números de una modalidad"): seis campos "Número 1" … "Número 6" (`n1`…`n6`), 6 columnas desde 768 px y 2 filas de 3 por debajo; `type="text"`, `inputmode="numeric"`, `maxlength="2"`, `autocomplete="off"`. Ver § 2.
   - **`fieldset` "Período (opcional)"** (leyenda `sim.periodo`, ayuda `sim.ayuda_periodo`): "Fecha desde" y "Fecha hasta" con `<input type="date">` (sin `showPicker()`, D-27), juntas en la misma fila desde 768 px. Siempre desplegado (sin `<details>`): son dos campos y plegarlos agregaría un estado más.
   - **Acción** al pie: "Simular" (principal, `data-variante="principal"`, estado `sim.simulando`). Sin "Cancelar" (no hay nada que cancelar en una consulta).
4. **Resultado**, solo con una consulta válida:
   - **"Resumen"** (`h2`) con `ListaDatos`: Combinación (los seis números como bolillas pequeñas de dos dígitos, ordenados; el texto accesible es la lista "03, 07, 11, 15, 28, 42"), Período ("del 01/01/2020 al 31/12/2021"), Sorteos considerados, Premios (total y, debajo, uno por modalidad: "REVANCHA: 2"). Si hay pendientes, una línea de texto `sim.pendientes` al pie del resumen (RN-13), sin insignia ni color de alerta: es información, no un error.
   - **"Premios"** (`h2` con `id="premios"`, `tabindex="-1"`, `scroll-margin-top` de 16 px, como `#todos-los-sorteos`): `BarraResultados` ("Premios 1 a 20 de 47", sin filtros aplicados) → `DataTable` → `Pagination` (20 por página, enlaces con `#premios`).
   - Sin premios: `EmptyState` variante `sin_resultados`, título `h3` (`sim.sin_premios` o `sim.sin_informacion`), icono `circle-dashed`, **sin acción**. Ocupa el lugar de la barra, la tabla y la paginación.

**Tabla de premios** (`DataTable`, tipos de columna de § 4.4):

| Columna | Tipo | Contenido |
|---------|------|-----------|
| Sorteo | Identificador (primer dato, enlace) | "N.º 3200" → `/resultados/3200/` |
| Fecha | Fecha | dd/mm/aaaa |
| Modalidad | Texto (`translate="no"`) | Nombre vigente de la modalidad |
| Aciertos | Cifra | "6 aciertos" / "1 acierto" |
| Categoría | Texto | Categoría de la comparación; si está en revisión, debajo la `Insignia` "Información en revisión" (estado de § 4.5 para "En revisión") |
| Importe individual | Importe (derecha, cifras tabulares) | "$ 1.234,56" o, en texto común sin alinear como cifra, "Información de premios pendiente de publicación" |

A 360 px, cada renglón es una tarjeta compacta (§ 3.1): "N.º 3200 · 12/10/2025" como título enlazado y los demás datos con rótulo y valor en la misma línea.

```
1280 (columna de 48 rem)                         360
Simulación                                       Simulación
Qué premios habría obtenido una combinación…     Qué premios habría…
(i) Simulación sobre sorteos pasados. No …       (i) Simulación sobre sorteos…
┌───────────────────────────────────────────┐    ┌──────────────────────────┐
│ Combinación                               │    │ Combinación              │
│ Seis números distintos entre 00 y 45…     │    │ Número 1 Número 2 Número 3│
│ Número 1 Número 2 … Número 6              │    │ [ 03 ]   [ 07 ]   [ 11 ] │
│ [ 03 ]   [ 07 ]   … [ 42 ]                │    │ Número 4 Número 5 Número 6│
│ Período (opcional)                        │    │ [ 15 ]   [ 28 ]   [ 42 ] │
│ Fecha desde [  📅]  Fecha hasta [  📅]     │    │ Período (opcional)       │
│                           (( Simular ))   │    │ Fecha desde [        📅] │
└───────────────────────────────────────────┘    │ Fecha hasta [        📅] │
Resumen                                          │ ((      Simular       )) │
Combinación   (03)(07)(11)(15)(28)(42)           └──────────────────────────┘
Período       del 03/01/2014 al 10/12/2026       Resumen
Sorteos considerados   1.312                     Combinación (03)(07)(11)…
Premios       47                                 …
              TRADICIONAL: 30 · REVANCHA: 1 …    Premios
3 resultados no se pudieron determinar…          Premios 1 a 20 de 47
Premios                                          ┌──────────────────────────┐
Premios 1 a 20 de 47                             │ N.º 3200 · 12/10/2025    │
Sorteo   Fecha       Modalidad  Aciertos …       │ Modalidad    REVANCHA    │
N.º 3200 12/10/2025  REVANCHA   6 aciertos …     │ Aciertos     6 aciertos  │
…                                                │ …                        │
← 1 [2] 3 →   Página 2 de 3                      ← 1 [2] 3 →
```

## 2. Errores en la rejilla de 6

La rejilla de § 3.3 hoy no muestra errores por campo (el formulario de números de Administración informa uno solo para el bloque). Para la simulación se propone:

- Cada campo con error lleva `aria-invalid="true"` y `aria-describedby` hacia su mensaje.
- Los mensajes van **debajo de la rejilla**, no dentro de cada celda (en 2 filas de 3, una celda de ~100 px partiría "El 07 ya está en la combinación" en tres líneas): una línea por campo con el icono `circle-x`, empezando por el nombre del campo: "Número 5: El 07 ya está en la combinación".
- El resumen de errores de arriba enlaza a cada campo (§ 3.3).

## 3. Navegación global

Nueva sección **"Simulación"** (`nav.simulacion`) entre "Estadísticas" y "Mis jugadas", visible para todos los perfiles, con el indicador de sección actual de § 4.2. Antes de aprobar, se comprueba con capturas a 1024 px (el ancho donde la navegación pasa a horizontal) que las secciones siguen en una línea con la sesión de un administrador (la más larga: Resultados, Estadísticas, Simulación, Mis jugadas, Administración, cuenta y "Menú"); si no entran, se propone el ajuste antes de implementarlo.

### 3.1 Comprobación (T001, 13/12/2026)

Interfaz de Django (`templates/base.html`) con la base de E2E (`preparar_e2e`), sesión de `admin@e2e.local`, tema claro y la página `/resultados/`. "Simulación" se agregó **solo en el DOM del navegador** (copia del `<li>` de "Estadísticas", con `aria-current="page"` para ver el indicador de sección actual); no se cambió ninguna plantilla. React (`nav-bar.tsx`, `account-menu.tsx`) tiene el mismo marcado y las mismas clases de la navegación y de la cuenta, así que se espera el mismo resultado; no se midió con Next.js.

| Ancho | Captura | ¿Una línea? | Alto del encabezado | Holgura (espacio libre entre la última sección y la cuenta) |
|-------|---------|-------------|---------------------|-------------------------------------------------------------|
| 1024 px | [nav-1024.png](../capturas/nav-1024.png) | **No**: la cuenta baja a una segunda línea | 129 px (hoy 65) | −77 px |
| 1024 px, correo de 16 caracteres o más | [nav-1024-correo-largo.png](../capturas/nav-1024-correo-largo.png) | **No** | 129 px | −120 px |
| 1280 px | [nav-1280.png](../capturas/nav-1280.png) | Sí | 65 px | 51 px (8 px con un correo de 16 caracteres o más) |
| 360 px, cerrado | [nav-360.png](../capturas/nav-360.png) | — (secciones plegadas en "Menú") | 65 px | Sin desplazamiento horizontal |
| 360 px, "Menú" abierto | [nav-360-menu.png](../capturas/nav-360-menu.png) | — "Simulación" tercera de la lista, entre "Estadísticas" y "Mis jugadas" | — | Sin desplazamiento horizontal |

**Conclusión: a 1024 px las secciones no entran en una línea con la sesión de un administrador.** Faltan 77 px con un correo corto y 120 px con uno que llega al tope de 16 caracteres del botón de la cuenta (`max-w-[16ch]`). A 1280 px entran en todos los casos.

Hallazgo previo, sin "Simulación": hoy a 1024 px entra con un correo corto (33 px de holgura) pero **ya se parte** con un correo de 16 caracteres o más (−10 px).

### 3.2 Ajuste de la cuenta entre 1024 y 1279 px (aprobado el 13/12/2026; se aplica en T023)

**Entre 1024 y 1279 px, el botón de la cuenta muestra solo el icono**: el correo visible del botón pasa a texto solo para lectores (`lg:max-xl:sr-only` en el `<span>` del correo, en `templates/ui/_menu_cuenta.html` y `frontend/src/app/_componentes/account-menu.tsx`). Por debajo de 1024 px (panel de "Menú") y desde 1280 px no cambia nada.

- Medido a 1024 px con el ajuste simulado en el navegador: **una línea**, encabezado de 65 px y 56 px de holgura, con correo corto y con correo largo (el botón pasa de 184/228 px a 52 × 44 px). Capturas: [nav-1024-propuesta.png](../capturas/nav-1024-propuesta.png) y, con la cuenta abierta, [nav-1024-propuesta-cuenta-abierta.png](../capturas/nav-1024-propuesta-cuenta-abierta.png).
- El nombre accesible no cambia (`aria-label` = `nav.cuenta` con el correo completo) ni el `title`: los guiones E2E que buscan el botón por su rol y nombre siguen sirviendo. El correo sigue a la vista en el panel de la cuenta (primera línea, sobre "Salir") y, sin scripts, el panel queda abierto, así que también se ve.
- Corrige además el hallazgo previo (correo largo a 1024 px).
- Exige una excepción a § 4 ("Ningún componente existente cambia de aspecto") para `AccountMenu` entre 1024 y 1279 px, y una línea en `ui/patrones.md` § 4.2 al copiar este patrón (T002).

Alternativas descartadas:

- Reducir el relleno de las secciones (`px-3` → `px-2`) entre 1024 y 1279 px: ahorra 40 px (5 secciones × 8 px), no alcanza para −77 ni para −120.
- Pasar la navegación horizontal a 1280 px: contradice la decisión de la spec 003 (Clarifications `/speckit-plan`: "horizontal desde 1024 px") y pliega las secciones en las pantallas de 1024 a 1279 px de todos los perfiles, no solo del administrador.

## 4. Lo que no cambia

Ningún componente existente cambia de aspecto ni de comportamiento, **salvo la excepción aprobada el 13/12/2026**: `AccountMenu` muestra solo el icono entre 1024 y 1279 px (§ 3.2), en Django y en Next.js. No se agrega ningún icono (los usados están en la lista cerrada: `circle-x`, `circle-dashed`, el de `Callout` informativo y los de `Pagination`).
