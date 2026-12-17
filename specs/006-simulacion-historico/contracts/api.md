# Contrato de la API v1 — Simulación

**Estado**: **aprobado por el responsable el 13/12/2026** (T004; CLAUDE.md: contrato primero).

Rigen las reglas comunes de [003] [`contracts/api.md`](../../003-modernizacion-ui-ux/contracts/api.md) § 1: prefijo `/api/v1/`, Problem Details con errores por campo y claves del catálogo, importes como cadena decimal, fechas `AAAA-MM-DD`, nombres de esquema únicos entre módulos. Router en `simulaciones/api.py`; tras implementarlo, `manage.py exportar_contratos` y `npm run api:tipos -w frontend`.

## 1. Operación

| Operación | Ruta | Nivel | Respuesta |
|-----------|------|:-----:|-----------|
| Simular | `GET /simulacion/?n1=&n2=&n3=&n4=&n5=&n6=&desde=&hasta=&pagina=` | P | `200` `SimulacionResultado`; `422` con errores por campo |

- **Sin sesión** (Const. III, FR-001): la respuesta es la misma con o sin sesión y para un administrador (AC-1.8, RN-01).
- **Sin escrituras** (RN-09): la operación no modifica nada; tampoco agrega avisos a la sesión.
- **Parámetros**: los de [research R-05](../research.md#r-05--validación-una-función-pura-compartida-por-la-vista-y-la-api). Todos opcionales. Sin ninguno de `n1`…`n6` → `200` con `consulta: null`.
- **`pagina`** nunca produce `422`: inválida → 1; mayor que la última → la última ([005] AC-10.3).

## 2. Esquemas

```text
SimulacionResultado
  consulta: ConsultaSimulada | null        # null: sin combinación (AC-1.10)
  resumen: ResumenSimulacion | null        # null cuando consulta es null
  premios: PaginaPremiosSimulados | null   # null cuando consulta es null

ConsultaSimulada
  numeros: list[int]            # los seis, en el orden de n1…n6 (para volver a llenar los campos)
  combinacion: list[int]        # ordenada de menor a mayor (AC-5.6)
  desde: date | null            # "Fecha desde" pedida
  hasta: date | null            # "Fecha hasta" pedida

ResumenSimulacion
  periodo_desde: date | null    # pedida o fecha del primer sorteo considerado (AC-4.3)
  periodo_hasta: date | null    # pedida o fecha del último sorteo considerado
  sorteos_considerados: int
  total_premios: int
  premios_por_modalidad: list[PremiosModalidadSimulada]   # solo modalidades con premios
  pendientes_determinacion: int                           # RN-13; la línea se muestra si > 0

PremiosModalidadSimulada
  modalidad: str                # valor de Modalidad ("REVANCHA")
  modalidad_nombre: str         # texto visible vigente (RN-02)
  cantidad: int

PaginaPremiosSimulados
  elementos: list[PremioSimulado]
  pagina: int
  paginas: int
  total: int
  desde: int                    # posición del primer renglón de la página (0 sin renglones)
  hasta: int

PremioSimulado
  concurso: int
  fecha: date
  modalidad: str
  modalidad_nombre: str
  aciertos: int
  categoria: str                # texto de la comparación ("Premio Revancha")
  importe: str | null           # cadena decimal ("1234.56"); null si importe_pendiente
  importe_pendiente: bool       # true → "Información de premios pendiente de publicación"
  en_revision: bool             # true → aviso "Información en revisión"
```

**No hay ningún campo con una suma de importes** (RN-04): la prueba de contrato lo verifica sobre el esquema exportado.

## 3. Ejemplo de error

```http
GET /api/v1/simulacion/?n1=07&n2=7&n3=&n4=50&n5=28&n6=42&desde=2022-01-01&hasta=2021-12-31
```

```json
{
  "type": "https://quini6.local/problemas/validacion",
  "title": "Datos inválidos",
  "status": 422,
  "detail": "Hay campos con errores.",
  "errores": [
    { "campo": "n2", "codigo": "sim.repetido", "mensaje": "El 07 ya está en la combinación" },
    { "campo": "n3", "codigo": "sim.falta_numero", "mensaje": "Falta el número 3" },
    { "campo": "n4", "codigo": "jugada.fuera_de_rango", "mensaje": "El número debe estar entre 00 y 45" },
    { "campo": "hasta", "codigo": "sim.periodo_invertido", "mensaje": "La fecha hasta no puede ser anterior a la fecha desde" }
  ]
}
```

Misma forma que todo `422` de la API ([003] `contracts/api.md` § 3). Los textos son los de [mensajes.md](mensajes.md), aprobados el 13/12/2026.

## 4. Pruebas exigidas

| Prueba | Criterio |
|--------|----------|
| Sin sesión, con sesión de usuario y de administrador → la misma respuesta | AC-1.1, AC-1.8 |
| Sin `n1`…`n6` → `consulta: null` | AC-1.10 |
| Cada error de AC-3.1 a AC-3.5 → `422` con el campo y la clave | AC-3.6, SC-004 |
| Página `0`, `abc` y mayor que la última → `200` con la página normalizada | AC-5.4 |
| Ningún renglón de Borrador u Observado; Premio Extra sin sus tres extracciones no aporta | AC-2.6, AC-2.8 |
| Categoría vacante e importe `0` no aparecen ni cuentan; importe no publicado → `importe_pendiente` | AC-2.14, AC-2.5 |
| `Jugada.objects.count()` sin cambios después de simular con sesión | SC-008 |
| El esquema exportado no tiene campos de suma de importes | RN-04, SC-006 |
