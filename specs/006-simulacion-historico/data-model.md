# Modelo de datos — Simulación de una combinación contra el histórico

**Feature**: [spec.md](spec.md) · **Research**: [research.md](research.md)

**Sin tablas, columnas ni migraciones nuevas.** La simulación no guarda nada (RN-09, FR-011): todo lo que sigue son tipos del dominio, calculados en cada consulta a partir de las versiones publicadas de [001] (`VersionNumeros`, `VersionPremios`, `CategoriaPremio`).

---

## 1. Entrada: `ConsultaSimulacion` (`dominio/simulacion.py`)

Resultado de `leer_consulta(parametros)` cuando no hay errores (R-05).

| Campo | Tipo | Regla |
|-------|------|-------|
| `numeros` | `tuple[int, ...]` (6) | En el orden de los campos `n1`…`n6`; cada uno entre 0 y 45 ([001] RN-01); distintos entre sí ([001] RN-03) |
| `combinacion` | `Numeros` (`frozenset[int]`) | Derivado de `numeros`; es lo que recibe `comparar_jugada` (AC-5.6: el orden no influye) |
| `desde` | `date \| None` | "Fecha desde", inclusive (RN-07) |
| `hasta` | `date \| None` | "Fecha hasta", inclusive; si ambas existen, `desde <= hasta` (RN-07, AC-3.4) |
| `pagina` | `str` | Sin validar aquí: la normaliza `paginar` (inválida → 1, mayor que la última → la última, [005] AC-10.3) |

**`ErroresConsulta`** (`frozen`): `por_campo: dict[str, tuple[str, dict]]` campo → (clave del catálogo, valores), y `valores: dict[str, str]` con el primer valor ingresado de cada campo, para volver a llenar el formulario (AC-3.6; `QueryDict.get` daría el último de un parámetro repetido). Campos posibles: `n1`…`n6`, `desde`, `hasta`. Un error por campo, en este orden de prioridad: vacío (`sim.falta_numero`) → no entero o fuera de rango (`jugada.fuera_de_rango`) → repetido (`sim.repetido`, en el segundo campo con el mismo valor). Fechas: `error_de_fecha` de `dominio/periodos.py`; `desde > hasta` → `sim.periodo_invertido` en `hasta`.

**Sin consulta**: si la dirección no trae ninguno de `n1`…`n6`, `leer_consulta` devuelve `None` (AC-1.10), aunque traiga `desde`, `hasta` o `pagina`.

## 2. Insumo: `SorteoPublico` (`resultados/consultas.py`)

Una fila por sorteo considerado, armada por `datos_publicados(desde, hasta)` (R-03).

| Campo | Tipo | Origen |
|-------|------|--------|
| `numero` | `int` | `Concurso.numero` |
| `fecha` | `date` | `Concurso.fecha_sorteo` |
| `datos` | `DatosConcurso` | `datos_concurso()` con solo versiones `PUBLICADA` precargadas: modalidades aplicables ([001] RN-13), números publicados (incluidos los "En revisión"), premios publicados con sus categorías |

**Considerado** (FR-004): concurso del período con al menos una `VersionNumeros` `PUBLICADA` en alguna modalidad aplicable. Un concurso con solo premios publicados no cuenta (no hay con qué comparar).

## 3. Cambio compatible en `dominio/comparacion.py`

| Elemento | Cambio | Motivo |
|----------|--------|--------|
| `ResultadoModalidad.codigo_categoria` | **Nuevo**: `str \| None = None`; `PRIMER`, `SEGUNDO`, `TERCER`, `UNICO` o `GANADORA` cuando `resultado_premio` es `CON_PREMIO` | La simulación lee `ganadores` e `importe_individual` de esa categoría (RN-12). No cambia ningún texto ni resultado de la comparación (R-06) |
| Ramas `fecha_sorteo < FECHA_VIGENCIA_REGLAS` | **Se quitan** de `_comparar_extraccion` y `_comparar_premio_extra` | RN-11 (modifica [001] RN-33), FR-015 |
| `FECHA_VIGENCIA_REGLAS` (`dominio/tipos.py`) | Se conserva; el comentario pasa a citar solo [002] RN-25 | La usa la extracción, que no cambia (R-02) |

## 4. Salida: `Simulacion` (`dominio/simulacion.py`)

Resultado de `simular(combinacion, sorteos, desde, hasta)`.

| Campo | Tipo | Regla |
|-------|------|-------|
| `combinacion_ordenada` | `tuple[int, ...]` | De menor a mayor, para mostrar "03 07 11 15 28 42" (AC-5.6) |
| `periodo_desde` / `periodo_hasta` | `date \| None` | El pedido; sin "Fecha desde" (o "hasta"), la fecha del primer (o último) sorteo considerado; ambos `None` si no hay sorteos considerados y no se pidió período (AC-4.1 a AC-4.3) |
| `sorteos_considerados` | `int` | Cantidad de `SorteoPublico` recibidos (AC-1.1, AC-1.5, AC-4.4) |
| `premios` | `tuple[PremioSimulado, ...]` | Ver § 5; ya ordenados (FR-009) |
| `premios_por_modalidad` | `tuple[tuple[Modalidad, int], ...]` | Solo modalidades con al menos un premio, en `ORDEN_MODALIDADES` (FR-007) |
| `pendientes_determinacion` | `int` | Resultados `PENDIENTE_DETERMINACION` del período (RN-13); la línea del resumen se muestra solo si es > 0 |

Derivados: `total_premios = len(premios)`; `sin_premios = sorteos_considerados > 0 and not premios` (AC-1.5); `sin_informacion = sorteos_considerados == 0` (AC-1.9, AC-4.4). **No existe ningún campo de suma de importes** (RN-04): una prueba estructural lo verifica.

## 5. `PremioSimulado` (`dominio/simulacion.py`)

Un renglón del listado: un sorteo y una modalidad con resultado "Con premio" que no es de una categoría vacante (RN-03, RN-12).

| Campo | Tipo | Origen |
|-------|------|--------|
| `concurso` | `int` | `SorteoPublico.numero` (enlace a `/resultados/{numero}/`) |
| `fecha` | `date` | `SorteoPublico.fecha` |
| `modalidad` | `Modalidad` | `ResultadoModalidad.modalidad` |
| `aciertos` | `int` | `ResultadoModalidad.aciertos` (en Premio Extra, aciertos en el conjunto, [001] RN-31) |
| `categoria` | `str` | `ResultadoModalidad.categoria` (texto de la comparación, RN-02) |
| `importe` | `Decimal \| None` | `ResultadoModalidad.importe`: importe individual publicado ([001] RN-27) |
| `importe_pendiente` | `bool` | `True` → "Información de premios pendiente de publicación" (AC-2.5) |
| `en_revision` | `bool` | `AVISO_EN_REVISION` en `ResultadoModalidad.avisos` (RN-05, AC-2.7) |

**Regla de inclusión** (por cada `ResultadoModalidad` de cada sorteo):

| `resultado_premio` | Condición | Efecto |
|--------------------|-----------|--------|
| `CON_PREMIO` | premios publicados y la categoría alcanzada tiene `ganadores == 0` o `importe_individual == 0` | Se descarta: categoría vacante (RN-12, AC-2.14) |
| `CON_PREMIO` | cualquier otro caso | `PremioSimulado` (con importe o con `importe_pendiente`) |
| `PENDIENTE_DETERMINACION` | — | Suma 1 a `pendientes_determinacion` (RN-13, AC-2.12) |
| `SIN_PREMIO`, excluida (RN-53) o `None` (no publicado) | — | Se ignora (RN-01, RN-03, RN-06) |

**Orden** (FR-009, AC-1.3): `fecha` descendente, `concurso` descendente, `modalidad` según `ORDEN_MODALIDADES`.

## 6. Página

La vista y la API paginan `Simulacion.premios` con `quini6.tablas.paginar(…, tamano=20)` (FR-009, AC-5.1, AC-5.4): `pagina`, `paginas`, `total`, `desde`, `hasta` (índices del renglón, para "Premios 1 a 20 de 47"), y los 20 `PremioSimulado` de la página.
