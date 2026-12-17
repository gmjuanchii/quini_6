# Catálogo de mensajes — textos nuevos de la spec 006

**Plan**: [../plan.md](../plan.md) | **Catálogos anteriores**: [003](../../003-modernizacion-ui-ux/contracts/mensajes.md) (reglas de redacción y formato), [005](../../005-sistema-diseno-patrones/contracts/mensajes.md) (cantidades, nombre por destino, forma neutra) | **Research**: R-11

**Formato verificable** (el de [003] y [005]): una clave por fila; el texto es la celda "Texto" hasta la primera marca. La prueba `tests/unit/test_mensajes_catalogo.py` suma este catálogo a los anteriores.

**Aprobación**: textos aprobados por el responsable el 13/12/2026 (T003).

**Marcas**: **✓** texto aprobado · **‡** texto propuesto, pendiente de aprobación · **=** clave existente que se reutiliza sin cambios (no se agrega al catálogo).

**Forma neutra** ([003] FR-035, [005] P-09): sin voseo, tuteo ni usted. **Cantidades**: toda clave con una cantidad que puede valer 1 tiene su gemela `_uno`.

---

## 1. Navegación y encabezado

| Clave | Texto |
|-------|-------|
| `nav.simulacion` | Simulación ✓ |
| `nav.volver_simulacion` | ← Simulación ✓ (16/12/2026, a pedido del responsable: "Volver" del detalle de un sorteo abierto desde la Simulación) |
| `sim.titulo` | Simulación ✓ |
| `sim.bajada` | Qué premios habría obtenido una combinación de seis números en los sorteos ya publicados. ✓ |
| `sim.leyenda` | Simulación sobre sorteos pasados. No predice resultados futuros. ✓ |

## 2. Formulario

| Clave | Texto |
|-------|-------|
| `sim.combinacion` | Combinación ✓ |
| `sim.numero_n` | Número {n} ✓ |
| `sim.ayuda_combinacion` | Seis números distintos entre 00 y 45, en cualquier orden. ✓ |
| `sim.periodo` | Período (opcional) ✓ |
| `sim.ayuda_periodo` | Sin fechas, se consideran todos los sorteos publicados. ✓ |
| `listado.fecha_desde` / `listado.fecha_hasta` | = "Fecha desde" / "Fecha hasta" (rótulos de los filtros de listados) |
| `sim.simular` | Simular ✓ |
| `sim.simulando` | Simulando… ✓ |
| `sim.otra_combinacion` | Simular otra combinación ✓ (16/12/2026, a pedido del responsable) |

## 3. Errores

| Clave | Texto |
|-------|-------|
| `sim.falta_numero` | Falta el número {n} ✓ |
| `jugada.fuera_de_rango` | = El número debe estar entre 00 y 45 |
| `sim.repetido` | El {nn} ya está en la combinación ✓ |
| `sim.periodo_invertido` | La fecha hasta no puede ser anterior a la fecha desde ✓ |
| `gral.fecha_invalida`, `fecha.inexistente` | = (mismos textos que Estadísticas, `dominio/periodos.error_de_fecha`) |
| `sim.errores_resumen` | Revisar los datos marcados para simular. ✓ |
| `sim.error_campo` | {campo}: {mensaje} ✓ (formato aprobado en patrones.md § 2, T002, 13/12/2026) |

## 4. Resumen

| Clave | Texto |
|-------|-------|
| `sim.resumen` | Resumen ✓ |
| `sim.dato_combinacion` | Combinación ✓ |
| `sim.dato_periodo` | Período ✓ |
| `sim.periodo_del_al` | del {desde} al {hasta} ✓ |
| `sim.dato_sorteos` | Sorteos considerados ✓ |
| `sim.dato_premios` | Premios ✓ |
| `sim.premios_modalidad` | {modalidad}: {n} ✓ |
| `sim.pendientes` | {n} resultados no se pudieron determinar porque falta información publicada. ✓ |
| `sim.pendientes_uno` | 1 resultado no se pudo determinar porque falta información publicada. ✓ |

## 5. Listado y estados

| Clave | Texto |
|-------|-------|
| `sim.titulo_premios` | Premios ✓ |
| `sim.barra_premios` | Premios {desde} a {hasta} de {total} ✓ |
| `sim.barra_premios_uno` | 1 premio ✓ |
| `sim.col_sorteo` | Sorteo ✓ |
| `sim.col_fecha` | Fecha ✓ |
| `sim.col_modalidad` | Modalidad ✓ |
| `sim.col_aciertos` | Aciertos ✓ |
| `sim.col_categoria` | Categoría ✓ |
| `sim.col_importe` | Importe individual ✓ |
| `sim.sin_premios` | La combinación no obtuvo premios en los {n} sorteos considerados. ✓ |
| `sim.sin_premios_uno` | La combinación no obtuvo premios en el único sorteo considerado. ✓ |
| `sim.sin_informacion` | No hay sorteos publicados en el período elegido (0 sorteos considerados). ✓ |
| `rot.premios_pendientes` | = Información de premios pendiente de publicación (texto de [001] RN-27; el mismo de la comparación y del detalle del sorteo) |
| `rot.en_revision` | = Información en revisión (insignia pública de [005] `ui/patrones.md` § 4.5; RN-05, FR-013) |
| `rot.n_aciertos` / `rot.n_aciertos_uno` | = "{n} aciertos" / "1 acierto" |

Las claves marcadas con "=" se confirmaron por su nombre real en `dominio/mensajes.py` el 13/12/2026 (T003); no se cambia su texto.
