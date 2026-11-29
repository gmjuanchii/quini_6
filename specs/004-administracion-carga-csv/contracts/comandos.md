# Contrato de comandos

**Plan**: [../plan.md](../plan.md) | **Research**: R-07, R-15 | **Base**: [001] [comandos.md](../../001-quini6-mvp/contracts/comandos.md), [002] [comandos.md](../../002-extraccion-historica-csv/contracts/comandos.md)

| Comando | Comportamiento | Salida | Ref. |
|---------|----------------|--------|------|
| `python manage.py procesar_cargas [--una-vez]` | **Nuevo.** Trabajador de las cargas confirmadas: toma las cargas En curso por orden de confirmación y procesa sus archivos pendientes en orden, cada uno en una transacción; reanuda lo que quedó a medias; en cada vuelta elimina las revisiones vencidas. **Una sola instancia**, aparte de `procesar_extracciones`. `--una-vez` procesa lo pendiente y termina (pruebas y E2E) | Una línea por archivo: `Carga {id}, archivo {orden}: {resultado}` | FR-009, FR-017, R-07 |
| `python manage.py otorgar_admin <correo>` | **Cambia**: usa `cuentas.servicios.otorgar_permiso` con autor "consola" y registra el `CambioPermiso`. Si la cuenta ya es administradora, no registra nada | `permisos.otorgado`; `permisos.no_existe` (código 1); `permisos.ya_es_admin` (código 0, sin cambios) | AC-4.8, RN-19 |
| `python manage.py quitar_admin <correo>` | **Cambia**: usa `cuentas.servicios.quitar_permiso` con autor "consola"; rechaza dejar la aplicación sin administradores | `permisos.quitado`; `permisos.no_existe` (código 1); `permisos.ultimo_admin` (código 1) | AC-4.8, RN-18 |
| `python manage.py procesar_extracciones` | Sin cambios ([002]) | — | NFR-007 |
| `python manage.py exportar_contratos` | Sin cambios de comportamiento; exporta las operaciones y los textos nuevos | — | [003] |
| `python manage.py preparar_e2e` | **Cambia**: agrega los datos deterministas de los guiones de 004 (dos administradores y una cuenta común, un sorteo publicado a mano, archivos CSV de muestra en `e2e/datos/cargas/`) | — | R-20 |

Despliegue: `procesar_cargas` corre como un servicio más, igual que `procesar_extracciones` (mismo código y variables `QUINI6_*`).

## Ampliación (26/11/2026)

| Comando | Comportamiento | Salida | Ref. |
|---------|----------------|--------|------|
| `python manage.py procesar_cargas [--una-vez]` | **Cambia** (si se aprueba **P-05**): en cada vuelta, además de las cargas, elimina los lotes de publicación `PREPARADA` vencidos y procesa hasta 200 bloques pendientes del lote `EN_CURSO` más antiguo (uno por transacción, research R-24); reanuda el lote interrumpido desde su primer bloque pendiente. Sigue siendo **una sola instancia** | Además: `Publicación {id}: {publicados} publicados, {fuera} fuera` al terminar cada lote | FR-037, AC-8.10, R-24 |
| `python manage.py preparar_e2e` | **Cambia**: agrega 120 sorteos deterministas de dos años (con Observados, sin fuente, con advertencias, con pérdida de dato publicado, publicados y con jugadas) para los guiones `004-hu06` a `004-hu09` | — | R-30 |

No se agrega un comando para eliminar sorteos: la eliminación solo existe en la pantalla y en la API (HU-09).
