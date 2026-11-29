# Contrato de lectura e interpretación del CSV

**Plan**: [../plan.md](../plan.md) | **Research**: R-02 a R-05, R-12 | **Reglas**: RN-01 a RN-17 | **Origen del formato**: [002] [csv.md](../../002-extraccion-historica-csv/contracts/csv.md)

Este documento fija cómo `dominio/carga/` lee un archivo de cualquier versión del contrato de [002] y cómo lleva cada valor al modelo de [001]. No cambia el contrato de [002] (Fuera del alcance).

## 1. Gramáticas por versión

### 1.1 Columnas

| # | 3.0 | 2.0 | 1.0 |
|---|-----|-----|-----|
| 1–20 | `version_contrato` … `importe_individual` | Iguales | Iguales |
| 21 | `datos_sin_corroborar` | `se_acumula_segun_fuente` (se ignora) | `se_acumula_segun_fuente` (se ignora) |
| 22 | `procedencia` | `importe_trasladado` (se ignora) | `importe_trasladado` (se ignora) |
| 23 | `discrepancias` | `datos_sin_corroborar` | `datos_sin_corroborar` |
| 24 | `observaciones` | `procedencia` | `procedencia` |
| 25 | `numeros_pozo_extra` | `discrepancias` | `discrepancias` |
| 26 | — | `observaciones` | `observaciones` |
| 27 | — | `numeros_pozo_extra` | — |

La versión se identifica por el **encabezado completo** (nombres y orden exactos). Cualquier otro encabezado → RN-15 (6).

### 1.2 Valores que cambian entre versiones

| Columna | 1.0 | 2.0 y 3.0 |
|---------|-----|-----------|
| `modalidad` | `Tradicional – Primer Sorteo` · `Tradicional – La Segunda` · `Revancha` · `Siempre Sale` · `Premio Extra` · `No disponible` | `Tradicional` · `La Segunda` · `Revancha` · `Siempre Sale` · `Pozo Extra` · `No disponible` |
| `importe_individual` | Importe · `No corresponde` (vacante) · `No disponible` · `Sin determinar` | Importe (`0.00` vacante, calculado) · `No disponible` · `Sin determinar` |
| `procedencia` | Sin tramos `Calculado` | Con tramos `Calculado` |
| Dato con discrepancia que no es importe | `Sin determinar` | Valor de la fuente prioritaria |
| `se_acumula_segun_fuente` (1.0, 2.0) | `Sí` · `No` · `No disponible` · `Sin determinar` (P-01) | Igual (2.0) |
| `importe_trasladado` (1.0, 2.0) | `No disponible` · `Sin determinar` (P-01) | Igual (2.0) |

Los demás valores posibles son los de la tabla de columnas de [002] csv.md, iguales en las tres versiones.

### 1.3 Gramática de las columnas de texto

- `procedencia`: tramos separados por ` | `; cada tramo `<dato>: <fuente> <dirección> <AAAA-MM-DD HH:MM:SS>; …` o `<dato>: Calculado: <cálculo>`. Un tramo que no respeta la gramática no invalida la fila: se conserva como texto y se advierte "Procedencia no reconocida" (‡), sin aportar fuente (RN-09).
- `discrepancias`: `<dato>: <tipo> — <valor> (<fuente>); …`, separados por ` | `. Se conservan como texto por dato (RN-10).
- `datos_sin_corroborar`: nombres de dato separados por `; `.
- `observaciones`, `sorteo_motivos`: textos separados por ` | `, conservados sin interpretar.

## 2. Lectura (RN-14, RN-15)

Orden de comprobación de los motivos que impiden cargar el archivo: research R-03. Errores de fila (la fila se descarta, el resto sigue):

| Código | Condición | Texto (clave) |
|--------|-----------|---------------|
| `COLUMNAS` | Cantidad de columnas distinta del encabezado | `carga.fila_columnas` |
| `VACIA` | Columna de valor vacía ([002] RN-36) | `carga.fila_vacia` |
| `VALOR` | Valor fuera de los posibles de su columna (incluye números fuera de `00`–`45`, `No corresponde` fuera de su lugar) | `carga.fila_valor` (AC-1.8: "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45" usa `carga.fila_numero`) |
| `VERSION` | `version_contrato` distinta de la del encabezado | `carga.fila_version` |
| `REPETIDA` | Otra fila con el mismo sorteo, modalidad y categoría (se informan las dos; la categoría no se carga) | `carga.fila_repetida` |
| `FORMULA` | Celda que empieza con `=`, `+`, `-`, `@`, tabulación o retorno de carro sin apóstrofo | `carga.fila_formula` |

## 3. Correspondencia con el modelo de [001]

### 3.1 Sorteo

| Del archivo | Al modelo | Regla |
|-------------|-----------|-------|
| `sorteo_numero` | `Concurso.numero` (identifica el sorteo) | RN-01 |
| `sorteo_fecha` válida, sorteo nuevo | `Concurso.fecha_sorteo` | RN-01 |
| `sorteo_fecha` `No disponible`/`Sin determinar`, sorteo nuevo | No se carga: "Sin fecha: no se puede crear el sorteo" | RN-01 |
| `sorteo_fecha` `No disponible`/`Sin determinar`, sorteo existente | Se conserva la fecha registrada; advertencia `carga.fecha_conservada` | RN-01 |
| `sorteo_fecha` distinta de la registrada | No se carga: "La fecha del archivo no coincide con la registrada" | RN-01, D-03 |
| `sorteo_estado` = `No recuperado` | No crea ni modifica nada: "No recuperado: no se carga" + motivos | RN-13 |
| `sorteo_estado` = `Con inconsistencias` sin `Sin determinar` | Borrador con advertencia | RN-12 |
| `sorteo_estado`, `sorteo_motivos`, `sorteo_combina_fuentes`, `sorteo_sin_corroborar` | `OrigenVersion.sorteo` (solo administradores) | RN-10 |
| Datos del sorteo distintos entre filas | Todas sus filas son error; el sorteo no se carga | Casos límite |

### 3.2 Modalidades

| Del archivo (`nombre_modalidad` de [002]) | Modalidad de [001] |
|--------------------------------------------|--------------------|
| `Tradicional` (1.0: `Tradicional – Primer Sorteo`) | `PRIMER_SORTEO` |
| `La Segunda` (1.0: `Tradicional – La Segunda`) | `LA_SEGUNDA` |
| `Revancha` | `REVANCHA` |
| `Siempre Sale` | `SIEMPRE_SALE` |
| `Pozo Extra` (1.0: `Premio Extra`) | `PREMIO_EXTRA` |

- **Informada**: al menos una fila con `categoria` ≠ `No disponible`. Una modalidad con la observación "No informada por las fuentes" no se agrega ni se modifica (RN-02).
- **Sorteo nuevo**: se crea con las modalidades informadas; Premio Extra solo si Primer Sorteo, La Segunda y Revancha también se crean ([001] RN-13); si no, advertencia `admin.premio_extra_requiere` (texto vigente de [001]) con el sorteo y la fila de la primera fila de Pozo Extra (caso límite: "se informa por fila"), y Premio Extra no se crea.
- **Sorteo existente**: las modalidades no cambian. Una informada que no es aplicable → sus datos no se cargan, advertencia "La modalidad <nombre> no es aplicable a este sorteo" (`<nombre>` = `Modalidad.nombre` de [001]). Las no informadas no se quitan.

### 3.3 Números (RN-03)

| Situación en las filas de la modalidad | Resultado |
|----------------------------------------|-----------|
| Seis valores `00`–`45`, distintos, ascendentes e iguales en todas las filas | `VersionNumeros.n1`…`n6` |
| Seis válidos con discrepancia `numeros` (2.0, 3.0) | Se carga ese valor; bloque **Observado** con el motivo de la discrepancia |
| Alguno `No disponible` | Bloque no se carga; advertencia "Números no disponibles: no se cargan" |
| Alguno `Sin determinar` | Bloque no se carga; advertencia "Números sin determinar: no se cargan" |
| Distintos entre filas | Bloque no se carga; error por sorteo `carga.numeros_distintos` |
| Pozo Extra: `numero_1`…`numero_6` = `No corresponde` | Esperado; no se carga nada ([001] RN-15) |
| Pozo Extra: `numeros_pozo_extra` | No se carga; si difiere de la unión de los números que quedan cargados de las tres modalidades, advertencia `carga.pozo_extra_distinto` |

### 3.4 Premios

**Categorías** (RN-04): `Primer Premio` / `Segundo Premio` / `Tercer Premio` → `PRIMER` / `SEGUNDO` / `TERCER` (Primer Sorteo y La Segunda); `Premio Revancha` → `UNICO`; `Categoría ganadora` → `GANADORA` (Siempre Sale, Premio Extra). `Categoría de N aciertos` → no se carga, advertencia `carga.categoria_n_aciertos`. Una categoría que no pertenece a la modalidad → error de fila. Una categoría que el archivo no trae queda "no disponible" (`NULL`).

| Columna | Valor | Al modelo | Estado del bloque |
|---------|-------|-----------|-------------------|
| `aciertos` (Siempre Sale) | `0`–`6` | `aciertos_categoria_ganadora` | — |
| `aciertos` (Premio Extra) | `6` · `5` · `4` | `aciertos_categoria_ganadora` | — |
| `aciertos` (Premio Extra) | `Sin ganadores` | `sin_ganadores = True` | — |
| `aciertos` (categorías fijas) | Debe ser 6/5/4 (6 en Revancha) | No se guarda; si no coincide, advertencia `carga.aciertos_distintos` | — |
| `aciertos` | `No disponible` | `NULL` | — |
| `aciertos` | `Sin determinar` | `NULL` | Observado |
| `ganadores` | Entero ≥ 0 | `PremioCategoria.ganadores` | — |
| `ganadores` | `No disponible` | `NULL` (nunca 0) | — |
| `ganadores` | `Sin determinar` | `NULL` | Observado |
| `pozo_destinado` | Importe (publicado o `Calculado`) | `importe_categoria` (Decimal exacto) | — |
| `importe_individual` | Importe (incluido `0.00` `Calculado`) | `importe_individual` | — |
| `importe_individual` (1.0) | `No corresponde` | `NULL` (nunca 0) | — |
| `pozo_destinado` / `importe_individual` | `No disponible` | `NULL` | — |
| `pozo_destinado` / `importe_individual` | `Sin determinar` | `NULL` | Observado |
| — | (ninguna versión lo trae) | `pozo_vacante_acumulado = NULL`, salvo conservado (RN-11) | — |
| `estado_pozo` | `Vacante` con ganadores ≠ 0 o `Con ganadores` con 0 | No se guarda; advertencia `carga.estado_pozo_incoherente` | — |
| `estado_pozo` | `Pendiente` | Los datos de premios de esa fila quedan `NULL` | — |

- **Valores calculados** (RN-07, D-01): solo dos cálculos de [002] (`dominio/extraccion/tipos.py`) se cargan como valores comunes: `pozo_destinado` con `Calculado: importe individual × ganadores` (`CALCULO_POZO`) e `importe_individual` con `Calculado: sin ganadores` (`CALCULO_VACANTE`). El tramo se guarda en `OrigenVersion.datos[...].calculo` y se muestra solo a los administradores ("Calculado: <cálculo>"). `numeros_pozo_extra` con `Calculado: unión de Tradicional, La Segunda y Revancha` (`CALCULO_POZO_EXTRA`) es lo esperado y no se carga (§ 3.3). **Cualquier otro valor `Calculado`** en una columna que se carga queda "no disponible" (`NULL`, sin dejar el bloque Observado) y se advierte `carga.calculo_no_previsto`.
- **Valor rechazado por [001] RN-22** (por ejemplo, Siempre Sale con 0 ganadores en la categoría ganadora): el dato queda `NULL` y el bloque Observado con el texto de [001] como motivo.
- **Sin corroborar** (`datos_sin_corroborar`, `sorteo_sin_corroborar`): no cambia el estado; marca por dato y advertencia `carga.sin_corroborar` (RN-12).

### 3.5 Bloque y versión (RN-11, RN-16)

- Un bloque es (modalidad, números) o (modalidad, premios). Se carga si tiene **algún dato cargable**; si todos sus datos son `No disponible`, no genera versión.
- **Conservación**: en premios, un dato `No disponible` (no `Sin determinar`) cuya versión **publicada vigente** tiene valor se escribe con ese valor y la marca `conservado` (también `pozo_vacante_acumulado`).
- **Comparación**: valores a escribir (después de conservar) contra la versión en trabajo, o la publicada si no hay en trabajo. Iguales → "Sin cambios".
- **Acción**: tabla de [data-model.md](../data-model.md) § 3.
- **Motivo de Observado** (`motivo_observacion`): `carga.motivo_observado` con la lista de datos en conflicto: "<dato>: <tipo> — <valor> (<fuente>); …" tal como lo trae `discrepancias`, o "<dato>: sin determinar", o el texto de [001] RN-22.
- **Fuente** (RN-09): research R-12.

### 3.6 Resultado por sorteo y por archivo

| Sorteo | Cuándo |
|--------|--------|
| `CREAR` — "Se crea" | El sorteo no existía y se crea (con o sin bloques) |
| `REEMPLAZAR` — "Reemplaza valores" | Existía y al menos un bloque cambia |
| `SIN_CAMBIOS` — "Sin cambios" | Existía y ningún bloque cambia |
| `NO_CARGAR` — "No se carga" + motivo | RN-01, RN-13, datos del sorteo distintos entre filas, o ninguna fila válida del sorteo |

| Archivo | Cuándo |
|---------|--------|
| "No se pudo cargar" + motivo | RN-15, o la cuenta perdió el permiso (R-08) |
| "Cargado con advertencias" | Hay errores de fila, advertencias o sorteos que no se cargan |
| "Cargado" | Todo lo demás, incluido un archivo con todos sus sorteos "Sin cambios" (AC-1.9) |

### 3.7 Lote (RN-17)

Archivos en el orden de selección; un sorteo en varios archivos lo carga cada archivo en orden (el posterior reemplaza al anterior según RN-11). La revisión previa advierte "El sorteo <n> figura también en <archivo>" en cada archivo involucrado.
