# Plan de implementación (Implementation Plan): Extraer y cargar sorteos desde Administración

**Rama**: `004-administracion-carga-csv` | **Fecha**: 25/11/2026 | **Spec**: [spec.md](spec.md)

**Entrada**: especificación funcional de `specs/004-administracion-carga-csv/spec.md`, con las aclaraciones del 25/11/2026 (preespecificación, `/speckit-specify`, `/speckit-clarify` y aprobación de RN-01 a RN-20).

**Ampliación (26/11/2026)**: HU-06 a HU-09 ("Administrar sorteos" con páginas y filtros, columna "Revisión", publicación de los sorteos filtrados y eliminación de sorteos), con RN-21 a RN-26, D-04 a D-07 y las cinco respuestas del `/speckit-clarify` del 26/11/2026. Sus decisiones son R-21 a R-30 en [research.md](research.md) y sus fases, de la 7 a la 10. **P-05, P-06, P-07 y el contrato de API § 5 aprobados** el 26/11/2026 (P-07: Constitución v1.3.0).

**Marco normativo**: [Constitución QUINI_6 v1.3.0](../../.specify/memory/constitution.md) (enmendada el 25/11/2026: excepción de D-01 en el Principio VIII; y el 26/11/2026: excepciones de la eliminación de sorteos en los Principios III, IV y IX, P-07). Se apoya en los planes de [001](../001-quini6-mvp/plan.md), [002](../002-extraccion-historica-csv/plan.md) y [003](../003-modernizacion-ui-ux/plan.md), cuyas decisiones siguen vigentes salvo donde [research.md](research.md) dice lo contrario.

## Resumen (Summary)

Un administrador sube uno o varios CSV de la extracción histórica de [002] (contrato 1.0, 2.0 o 3.0), ve una **revisión previa sin guardar nada** y confirma; cada archivo se carga por separado, siempre en **Borrador u Observado**, sobre **las mismas entidades de resultados de [001]** que leen las consultas públicas, las estadísticas y la comparación de jugadas. Los sorteos existentes reciben una versión nueva (corrección o reemplazo del borrador en preparación) sin perder la anterior, conservando los datos publicados que el archivo no trae. La procedencia, las discrepancias, las marcas "Calculado" y "Sin corroborar" y el archivo original quedan guardados para los administradores. Administración pasa a dos niveles con ruta de navegación, y el permiso de administrador se otorga y se quita desde la pantalla, con al menos un administrador siempre. Todo en las dos interfaces de [003].

**Enfoque técnico** (detalle en [research.md](research.md)):

1. **Dominio puro** `dominio/carga/`: lectura estricta de las tres gramáticas (R-02, R-03), interpretación por sorteo según RN-01 a RN-13 (R-04) y una única función `planificar` que decide cada bloque contra una instantánea del estado (R-05). La misma función produce la revisión previa y decide la carga al confirmar.
2. **App `cargas`**: la carga y sus archivos (contenido original en la base, R-14), revisión previa dentro de la solicitud ligada a la sesión y con vencimiento de 60 minutos (R-06), y un **trabajador propio `procesar_cargas`** que procesa los archivos confirmados en orden, uno por transacción, con avance por archivo (R-07, R-08).
3. **`resultados`**: funciones nuevas en `servicios.py` que aplican las transiciones de [001] desde un archivo, el modelo `OrigenVersion` con los metadatos por dato, la acción "Cargar desde archivo" con su origen en el historial y la advertencia "Se pierde un dato publicado" al publicar (R-09 a R-12).
4. **`cuentas`**: servicios de otorgar y quitar con bloqueo de filas para RN-18, historial `CambioPermiso` de solo agregado, comandos de consola sobre los mismos servicios (R-15).
5. **Interfaz**: entrada `/administracion/`, "Administrar sorteos" con dos botones iguales, componente nuevo `RutaNavegacion` y las pantallas de carga y permisos en Django y Next.js, con la API v1 contrato primero y la subida de archivos por Server Action que funciona sin scripts (R-16 a R-18).

**Ampliación (HU-06 a HU-09)**: el administrador filtra "Administrar sorteos" por año, número, período, estado y situación de revisión, en páginas de 50. Ve en la columna "Revisión" qué sorteos tienen errores bloqueantes, requieren publicación individual, tienen advertencias, están listos o no tienen pendientes. Publica en una sola operación los bloques listos de **todos** los sorteos filtrados, después de una confirmación que muestra lo que queda fuera y por qué. También elimina un sorteo con todo lo que depende de él (incluidas las jugadas), sin dejar registro. Enfoque técnico:

6. **Dominio puro**: `dominio/filtros_sorteos.py` valida los filtros (R-21) y `dominio/revision_sorteo.py` decide la situación de revisión con la prioridad de RN-22 (R-23).
7. **Una sola evaluación por bloque**: `revisar_para_publicar` se divide en un contexto precargado y las mismas funciones de consistencia, para que el listado, la confirmación del lote y la publicación individual nunca discrepen (SC-013). El listado calcula la completitud con dos consultas planas y evalúa completo solo lo que tiene bloques pendientes (R-22, NFR-009).
8. **Publicación en lote** con el patrón de la carga: preparar (`PublicacionLote` y `BloqueLote` con la instantánea de cada versión) → confirmar (cotejo una vez y "Confirmo las advertencias listadas") → procesar en el trabajador `procesar_cargas` (**P-05**), un bloque por transacción con `servicios.publicar` sin cambios en sus reglas (R-24).
9. **Eliminación completa** con `resultados.servicios.eliminar_concurso` en una transacción, con bloqueos, rechazo si está en uso y confirmación reforzada. Es la única vía de borrado del registro de cambios y de las jugadas de un sorteo (pruebas estructurales). Las cargas se conservan (R-25).
10. **API y pantallas**: operaciones nuevas y compatibles (`GET /admin/sorteos/listado/` y otras; la operación anterior no cambia), componentes `FiltrosSorteos`, `InsigniaRevision` y `ResumenLote` en las dos interfaces, bajo la pantalla 6 de [003] (R-26, R-27).

## Contexto técnico (Technical Context)

| Aspecto | Decisión | Ref. |
|---------|----------|------|
| **Lenguajes y versiones** | Python 3.12 + Django 5.2 LTS; Node 24 LTS; TypeScript 5 estricto (Next.js 16 / React 19) | [003] plan |
| **Dependencias principales** | **Ninguna nueva**. Python: `csv`, `hashlib`, `decimal` de la biblioteca estándar; `django-ninja` (`File`, `UploadedFile`). Node: las de `frontend/` | CLAUDE.md, R-17 |
| **Almacenamiento** | PostgreSQL 16 (producción y entorno paritario) y SQLite (pruebas y E2E). Tablas nuevas `cargas_carga`, `cargas_archivocargado` (contenido como `BinaryField`), `resultados_origenversion`, `cuentas_cambiopermiso`; campo nuevo `RegistroCambio.origen` (JSON). Sin funciones exclusivas de un motor | [data-model.md](data-model.md), R-14 |
| **Pruebas** | `pytest` (dominio, integración, API con matriz de acceso, contrato OpenAPI, estructurales, rendimiento SC-008), Vitest, Playwright + axe con un guion por historia contra Django y contra Next.js, con y sin scripts; concurrencia en el CI con PostgreSQL 16 | R-20 |
| **Plataforma objetivo** | Servidor Linux con HTTPS: Caddy → gunicorn (Django) y `next start`, más los trabajadores `procesar_extracciones` y **`procesar_cargas`** | R-07 |
| **Tipo de proyecto** | Monolito Django (dominio, API, plantillas durante la convivencia, trabajadores) + interfaz Next.js en el mismo origen | [003] R-01 |
| **Objetivos de rendimiento** | Revisión previa de un archivo anual (≈ 1,1 MB) ≤ 30 s (objetivo medido < 5 s); respuesta visible < 100 ms; sondeo del avance cada 3 s; presupuesto de JS de [003] R-24 para páginas privadas (≤ 200 kB) | NFR-004, SC-008, R-06 |
| **Restricciones** | Nada se publica solo; revisión sin escrituras en resultados; ningún desconocido como 0 ni vacante; `Decimal` exacto; archivos como datos (sin fórmulas, descarga como CSV adjunto); `no-store`; permiso verificado en cada solicitud; WCAG 2.2 AA, 360 px, sin scripts; la extracción de [002] sigue sin escribir en resultados | NFR-001 a NFR-008 |
| **Escala y alcance** | 7 rutas HTML nuevas (10 combinaciones de ruta y método) y 7 que cambian, 9 operaciones de API nuevas y 3 ampliadas, 4 modelos nuevos y 1 campo, 6 componentes nuevos, ≈ 110 textos (≈ 60 ‡), 1 comando nuevo y 3 que cambian, 5 guiones E2E. Pocos administradores; un lote anual por vez | [contracts/](contracts/) |
| **Cronograma orientativo** (una persona) | Fase 0: 2 días · Fase 1: 1 semana · Fases 2–3: 1,5 semanas · Fase 4: 3 días · Fase 5: 1,5 semanas · Fase 6: 3 días (≈ 5 semanas) | — |

**Ampliación (HU-06 a HU-09)**

| Aspecto | Decisión | Ref. |
|---------|----------|------|
| **Dependencias** | **Ninguna nueva** (paginación con `quini6/tablas.py`, componentes de [003] y de 004) | R-21, R-27 |
| **Almacenamiento** | Tablas nuevas `resultados_publicacionlote` y `resultados_bloquelote`; sin columnas nuevas en [001]; índice `(estado)` en las versiones solo si la medición lo pide. La revisión y la completitud no se guardan; la eliminación no deja filas | [data-model.md](data-model.md) § 6 a § 9, R-22 |
| **Trabajador** | `procesar_cargas` procesa también los lotes confirmados (**P-05**): un bloque por transacción, hasta 200 por vuelta, reanuda lo interrumpido | R-24 |
| **Objetivos de rendimiento** | Con 1.000 sorteos, cada página del listado (con o sin el filtro "Revisión") en ≤ 2 s; preparar un lote de 500 sorteos en ≤ 15 s; publicar un año (≈ 800 bloques) en ≈ 12 s en el trabajador | NFR-009, R-22, R-24 |
| **Restricciones** | El lote publica solo con [001] RN-17 completo por bloque y solo las versiones que se vieron en la confirmación; nada se publica sin cotejo; la eliminación es atómica, rechazada si el sorteo está en uso y sin registro (RN-25); dos pasos en toda acción destructiva o masiva (NFR-010); sin scripts todo funciona | RN-23 a RN-25 |
| **Escala y alcance** | 6 rutas HTML nuevas o que cambian (9 combinaciones de ruta y método), 6 operaciones de API nuevas y 1 ampliada, 2 modelos nuevos, 3 componentes nuevos, ≈ 85 textos (≈ 45 ‡), 1 comando que cambia, 4 guiones E2E | [contracts/](contracts/) |
| **Cronograma orientativo** | Fase 7: 3 días · Fase 8: 1 semana · Fase 9: 4 días · Fase 10: 1 semana (≈ 3,5 semanas) | — |

No quedan marcas `NEEDS CLARIFICATION`. La spec pidió reconstruir las versiones 1.0 y 2.0 del contrato; se reconstruyeron (R-02) y los dos detalles con certeza media se elevaron como **P-01**, junto con P-02 a P-04; el responsable los aprobó el 25/11/2026.

## Verificación contra la Constitución (Constitution Check)

*Compuerta: se evaluó antes de la Fase 0 y se reevaluó después del diseño de la Fase 1.*

| Principio | Cómo lo cumple el plan | Antes | Después del diseño |
|-----------|------------------------|:-----:|:------------------:|
| **I. SDD (no negociable)** | Cada ruta, operación, componente, texto y regla se vincula a un FR, AC o RN de la spec aprobada ([contracts/](contracts/) cita su requisito). Las decisiones técnicas no agregan comportamiento: donde el plan necesita algo que la spec no dice (textos ‡, datos cambiados a mano después de la carga, permiso perdido durante una carga, versión 1.0/2.0 con certeza media) lo eleva como P-01 a P-04. Las ideas fuera del alcance quedan en "Propuestas futuras" de la spec | ✅ | ✅ |
| **II. Trazabilidad** | Contratos con referencias por elemento; [quickstart.md](quickstart.md) vincula cada escenario con su AC; docstrings y pruebas citarán `[004]` + ID; guiones E2E por historia | ✅ | ✅ |
| **III. Acceso público / funciones personales** | Ninguna pantalla pública cambia. Lo cargado solo llega al público al publicarse, por las mismas consultas de [001] (FR-012); `OrigenVersion` no lo lee ninguna consulta pública (prueba estructural) | ✅ | ✅ |
| **IV. Aislamiento y seguridad** | Nivel Admin verificado en el servidor en cada GET, POST y operación de API (decorador y `@nivel("A")`); el permiso se lee en cada solicitud (FR-023); RN-18 con bloqueo de filas; revisión ligada a la sesión; archivos tratados como datos (lectura estricta, sin evaluar celdas, valores escapados), descarga `attachment` + `nosniff`; límites de tamaño antes de leer el cuerpo; `no-store`; CSRF e idempotencia. Next.js no decide permisos | ✅ | ✅ |
| **V. Sin apuestas ni pagos** | Sin funcionalidades económicas | ✅ | ✅ |
| **VI. Criterios verificables por personas no técnicas** | [quickstart.md](quickstart.md): escenarios observables desde la aplicación para cada AC | ✅ | ✅ |
| **VII. Español de Argentina** | Catálogo único con las claves de [contracts/mensajes.md](contracts/mensajes.md); fechas `dd/mm/aaaa`, horas `HH:MM`, importes `$ 1.234,56` con los filtros y `lib/formato.ts` de [003] | ✅ | ✅ |
| **VIII. Exactitud de reglas y datos** | **D-01 dentro de la excepción del Principio VIII (v1.2.0)**: el pozo destinado calculado (importe individual × ganadores) y el importe individual `0.00` de una vacante se cargan como valores comunes y el público los ve igual que un publicado una vez validados por un administrador (excepción a [001] RN-27, prevista en Const. VIII desde la v1.2.0), limitada a esos dos cálculos y con la marca "Calculado" conservada para los administradores (R-10); cualquier otro valor `Calculado` queda "no disponible" con advertencia (RN-07). Fuera de eso: ningún desconocido como 0 ni vacante (`No corresponde` de la 1.0 → "no disponible"), importes `Decimal` exactos, Premio Extra sin números propios, categorías de [001] RN-26, "Categoría de N aciertos" no se carga, controles de [001] RN-22 antes de cargar y al publicar | ⚠️ aprobada (v1.1.0) | ✅ (v1.2.0) |
| **IX. Integridad y trazabilidad** | Versiones nunca borradas (correcciones de [001] RN-23); `RegistroCambio` de solo agregado con la acción nueva y su origen; `CambioPermiso` de solo agregado; archivo original conservado sin modificar; procedencia por dato; inconsistencias como Observado con su motivo, nunca ocultas; datos conservados de la versión anterior marcados; idempotencia por clave y por valores (RN-16) | ✅ | ✅ |
| **X. Experiencia visual** | Solo los componentes que la spec necesita (ruta de navegación, tarjetas de la entrada, selector y resumen de archivos, origen y comparación), con tokens, variantes e iconos de [003]; botones iguales en "Administrar sorteos"; estados claros de revisión, avance, éxito, advertencia y error | ✅ | ✅ |
| **XI. Simplicidad** | ⚠️ Un **proceso trabajador nuevo** y una **app nueva**. Se justifican en "Seguimiento de complejidad". Sin dependencias nuevas; contenido en la base y no en un almacén de archivos; una sola función de decisión para la revisión y la carga; reutilización de los servicios, componentes, sondeo e idempotencia existentes | ⚠️ justificada | ⚠️ justificada |

**Resultado de la compuerta: APROBADA** con complejidad justificada (Principio XI). D-01, aprobada primero como desviación por el responsable, quedó formalizada como excepción del Principio VIII en la Constitución v1.2.0 (25/11/2026, hallazgo C1 de `/speckit-analyze`). No hay violaciones sin justificar.

### Ampliación (HU-06 a HU-09)

| Principio | Cómo lo cumple la ampliación | Antes | Después del diseño |
|-----------|------------------------------|:-----:|:------------------:|
| **I. SDD** | Todo se vincula a HU-06 a HU-09, RN-21 a RN-26 y D-04 a D-07; lo que la spec no dice (trabajador, textos ‡, formalización constitucional) se eleva como P-05 a P-07 (P-07 resuelta con la Constitución v1.3.0) | ✅ | ✅ |
| **II. Trazabilidad de requisitos** | Contratos y quickstart (§ 7 a § 12) citan su AC; guiones E2E por historia | ✅ | ✅ |
| **III. Acceso público / funciones personales** | Las pantallas públicas no cambian; un sorteo eliminado desaparece en la siguiente consulta (cálculo en cada consulta). **La eliminación borra las jugadas de los usuarios sin aviso** (D-05, enmienda de [001] RN-08), dentro de la excepción del Principio III (v1.3.0) | ⚠️ decidida por el responsable (D-05) | ✅ (v1.3.0) |
| **IV. Aislamiento y seguridad** | Nivel Admin en cada ruta y operación; la confirmación solo muestra la **cantidad** de jugadas; el lote está ligado a la sesión y vence; `volver` acepta solo rutas relativas propias (sin redirección abierta); CSRF, idempotencia y `no-store`. Eliminar las jugadas de otros usuarios al eliminar un sorteo es gestionar jugadas ajenas: queda dentro de la excepción del Principio IV (v1.3.0; hallazgo C2 de `/speckit-analyze`), sin que el administrador vea ni toque jugadas individuales | ⚠️ (C2) | ✅ (v1.3.0) |
| **V. Sin apuestas ni pagos** | Sin cambios | ✅ | ✅ |
| **VI. Criterios verificables** | [quickstart.md](quickstart.md) § 8 a § 11 | ✅ | ✅ |
| **VII. Español de Argentina** | Textos en [contracts/mensajes.md](contracts/mensajes.md) § 6 a § 9; fechas dd/mm/aaaa en filtros y resúmenes | ✅ | ✅ |
| **VIII. Exactitud** | El lote no relaja ninguna regla: cada bloque pasa por [001] RN-17 y RN-22 en el momento de publicarse; los Observados, los bloqueados y los que perderían un dato publicado nunca se publican en lote (RN-23); las advertencias se confirman con todas a la vista | ✅ | ✅ |
| **IX. Integridad y trazabilidad** | Las publicaciones en lote quedan en el historial de cada sorteo con su indicación (AC-8.11); las versiones nunca se borran por una corrección. **Pero eliminar un sorteo, incluso publicado, no deja ningún registro ni copia** (RN-25, clarify), dentro de la excepción del Principio IX (v1.3.0) | ⚠️ decidida por el responsable (RN-25) | ✅ (v1.3.0) |
| **X. Experiencia visual** | Componentes de [003] y tres nuevos con tokens e iconos con texto; estados claros de revisión, avance, éxito y peligro | ✅ | ✅ |
| **XI. Simplicidad** | Sin dependencias ni procesos nuevos (si se aprueba P-05); sin columnas calculadas guardadas; reutiliza el patrón preparar → confirmar → trabajador de la carga, la paginación y los servicios de publicación | ✅ | ✅ |

**Resultado de la compuerta de la ampliación: APROBADA** (26/11/2026). Las decisiones del responsable D-05 y RN-25, que chocaban con los Principios III, IV y IX (hallazgos C1 y C2 de `/speckit-analyze`), quedaron formalizadas como excepciones acotadas en la **Constitución v1.3.0** (P-07), siguiendo el precedente de D-01. No quedan desviaciones sin formalizar.

## Estructura del proyecto (Project Structure)

### Documentación (esta feature)

```text
specs/004-administracion-carga-csv/
├── spec.md
├── plan.md              # este archivo
├── research.md          # decisiones R-01 a R-20 y puntos P-01 a P-04
├── data-model.md        # entidades nuevas, cambios, transiciones y tipos del dominio
├── quickstart.md        # escenarios de verificación por historia
├── contracts/
│   ├── carga.md         # gramáticas 1.0/2.0/3.0 y correspondencia con el modelo de [001]
│   ├── rutas.md         # rutas HTML nuevas y cambiadas, ruta de navegación, enrutador
│   ├── api.md           # operaciones y esquemas nuevos de la API v1
│   ├── mensajes.md      # textos nuevos y cambiados (‡ = propuestos)
│   ├── componentes.md   # componentes nuevos y pantallas (+ § 4 ampliación)
│   ├── comandos.md      # procesar_cargas, otorgar_admin, quitar_admin (+ ampliación)
│   (los textos de HU-06 a HU-09 están en mensajes.md § 6 a § 9)
├── checklists/
└── tasks.md             # lo genera /speckit-tasks
```

### Código fuente (raíz del repositorio)

```text
dominio/
├── carga/                         # NUEVO (sin Django)
│   ├── tipos.py                   # data-model § 4
│   ├── limites.py                 # 5 MiB, 20 archivos, 50 MiB (R-13)
│   ├── gramaticas.py              # versiones 1.0, 2.0 y 3.0 (R-02)
│   ├── lectura.py                 # leer_archivo: RN-14, RN-15 (R-03)
│   ├── interpretacion.py          # interpretar: RN-01 a RN-13 (R-04)
│   ├── planificacion.py           # planificar: RN-11, RN-12, RN-16, RN-09 (R-05, R-12)
│   └── revision.py                # conteos y textos por archivo y lote (RN-17)
├── mensajes.py                    # + claves adm.*, carga.*, permisos.*
└── consistencia.py                # sin cambios (se reutiliza)
cargas/                            # NUEVA app
├── models.py                      # Carga, ArchivoCargado
├── consultas.py                   # instantánea del estado, listados
├── servicios.py                   # subir, confirmar, procesar archivo, descartar vencidas
├── views.py, urls.py, forms.py, api.py
├── migrations/0001_initial.py
└── management/commands/procesar_cargas.py
resultados/
├── models.py                      # + OrigenVersion, Accion.CARGAR_DESDE_ARCHIVO, RegistroCambio.origen
├── servicios.py                   # + crear_concurso_desde_archivo, cargar_bloque_desde_archivo; advertencia de pérdida
├── consultas.py                   # + origen y comparación para el panel (solo administración)
├── views_admin.py, api_admin.py   # listado "Administrar sorteos"; origen, comparación, historial
└── migrations/0003_origen_version.py
cuentas/
├── models.py                      # + CambioPermiso
├── servicios.py                   # + otorgar_permiso, quitar_permiso (RN-18, RN-19)
├── views_permisos.py, api.py      # Administrar permisos
├── management/commands/           # otorgar_admin, quitar_admin sobre los servicios
└── migrations/0002_cambio_permiso.py
quini6/
├── vistas_admin.py                # NUEVO: entrada /administracion/
├── limite_cuerpo.py               # NUEVO: rechaza lotes excedidos sin leer el cuerpo (R-13)
├── urls.py, api.py                # + rutas y routers nuevos
└── settings.py                    # DATA_UPLOAD_MAX_NUMBER_FILES explícito; middleware LimiteCuerpo
templates/
├── ui/_ruta_navegacion.html, _tarjeta_opcion.html, _selector_archivos.html,
│   _resumen_archivo.html, _panel_origen.html, _comparacion_valores.html   # NUEVOS
├── administracion/inicio.html     # NUEVO
├── cargas/*.html                  # NUEVOS
├── cuentas/permisos*.html         # NUEVOS
├── base.html                      # enlace "Administración" → /administracion/
└── resultados/admin/*.html, extracciones/*.html   # botones, ruta de navegación, origen
frontend/src/
├── app/administracion/page.tsx                    # NUEVO
├── app/administracion/cargas/(page, [id]/page, avisar/route).tsx   # NUEVOS
├── app/administracion/permisos/(page, [id]/quitar/page, avisar/route).tsx   # NUEVOS
├── app/administracion/concursos/…                 # botones, ruta de navegación, origen
├── components/(ruta-navegacion, tarjeta-opcion, selector-archivos, resumen-archivo,
│   panel-origen, comparacion-valores).tsx + historias   # NUEVOS
└── api/servidor.ts                                # + modo multipart (R-17)
infra/
├── Caddyfile                      # regla 1, límite del cuerpo, 413 (R-13, R-18)
└── lote-excedido.html             # NUEVO
contratos/                         # openapi.json y mensajes.json regenerados
e2e/recorridos/004-hu01-cargar.spec.ts … 004-hu05-trazabilidad.spec.ts   # NUEVOS
tests/
├── fixtures/cargas/               # archivos 1.0, 2.0 y 3.0 de muestra (R-02)
├── unit/carga/                    # gramáticas, lectura, interpretación, planificación
├── integration/test_004_*.py
└── api/test_cargas_api.py, test_permisos_api.py
```

**Decisión de estructura**: se mantiene el monolito Django en la raíz con una app por módulo (CLAUDE.md), se agrega `cargas` y el paquete puro `dominio/carga/`, y las pantallas nuevas se suman a `templates/` y `frontend/` según la convivencia de [003].

**Ampliación (HU-06 a HU-09)**, sobre la misma estructura:

```text
dominio/
├── filtros_sorteos.py             # NUEVO: leer_filtros (RN-21, R-21)
└── revision_sorteo.py             # NUEVO: evaluar_bloque, situacion (RN-22, R-23)
resultados/
├── models.py                      # + PublicacionLote, BloqueLote; RegistroCambioQuerySet.eliminar_de_concurso
├── consultas.py                   # + resumen por bloque, contexto de revisión en bloque, listado filtrado
├── servicios.py                   # revisar_para_publicar sobre el contexto; publicar(origen_lote=);
│                                  # + preparar_lote, confirmar_lote, procesar_bloques_lote,
│                                  #   descartar_lotes_vencidos, eliminar_concurso
├── views_admin.py, urls_admin.py  # listado con filtros y páginas; publicaciones/…; {numero}/eliminar/
├── api_admin.py                   # operaciones de contracts/api.md § 5
└── migrations/0004_publicacion_lote.py
jugadas/servicios.py               # + eliminar_jugadas_de_concurso (solo para eliminar_concurso)
cargas/management/commands/procesar_cargas.py   # + lotes de publicación (P-05)
templates/
├── ui/_filtros_sorteos.html, _insignia_revision.html, _resumen_lote.html   # NUEVOS
└── resultados/admin/listado.html (cambia), publicacion_lote.html, eliminar.html (NUEVOS)
frontend/src/
├── components/(filtros-sorteos, insignia-revision, resumen-lote).tsx + historias y pruebas   # NUEVOS
└── app/administracion/concursos/
    ├── page.tsx                   # listado con searchParams, filtros, páginas, revisión, ⋮
    ├── publicaciones/[id]/(page.tsx, avisar/route.ts)   # NUEVOS
    ├── [numero]/eliminar/page.tsx # NUEVO
    └── acciones.ts                # + Server Actions preparar, confirmar, eliminar
ui/variantes.json                  # + variantes de InsigniaRevision
e2e/recorridos/004-hu06-filtros.spec.ts … 004-hu09-eliminar.spec.ts   # NUEVOS; admin-sorteos.spec.ts ajustado
tests/
├── unit/test_filtros_sorteos.py, unit/test_revision_sorteo.py
├── unit/test_estructura_004.py    # + vías únicas de borrado
├── integration/test_004_listado.py, test_004_lote.py, test_004_eliminar.py, test_004_rendimiento_listado.py
└── api/test_sorteos_listado_api.py, test_lote_api.py, test_eliminar_api.py
```

## Fases de implementación

Cada fase termina con `ruff check .` limpio y `pytest` en verde; desde la Fase 5, también `lint`, `typecheck` y `test` de `frontend/` y los guiones E2E de lo construido. Orden por prioridad: HU-01, HU-02 y HU-03 (P1); HU-04 y HU-05 (P2).

### Fase 0 — Contratos y datos de prueba (2 días)

1. ~~Aprobación del responsable de [contracts/api.md](contracts/api.md) (contrato primero, [003] R-32), de los textos ‡ (P-03) y de P-01, P-02 y P-04.~~ **Hecho el 25/11/2026.**
2. Catálogo: claves de [contracts/mensajes.md](contracts/mensajes.md) en `dominio/mensajes.py` y su prueba de coincidencia.
3. Archivos de muestra en `tests/fixtures/cargas/` (1.0 y 2.0 a mano según R-02; 3.0 generados con `generar_csv`), incluidos los de [quickstart.md](quickstart.md) § 1.

### Fase 1 — Dominio de la carga (1 semana; HU-01)

1. `dominio/carga/tipos.py`, `limites.py`, `gramaticas.py`.
2. `lectura.py` con los ocho motivos de RN-15 y los errores de fila de RN-14.
3. `interpretacion.py` según [contracts/carga.md](contracts/carga.md) § 3.
4. `planificacion.py` (RN-11, RN-12, RN-16, conservación, fuente RN-09) y `revision.py` (conteos, RN-17).
5. Pruebas unitarias caso por caso, incluido SC-003.

### Fase 2 — Carga en Django (1 semana; HU-01, HU-03)

1. Modelos y migraciones (`cargas`, `OrigenVersion`, `RegistroCambio.origen`, `Accion`).
2. `resultados/servicios.py`: `crear_concurso_desde_archivo`, `cargar_bloque_desde_archivo`.
3. `cargas/servicios.py`: subir (límites, revisión previa, sesión, vencimiento), confirmar (idempotente), procesar archivo (transacción, bloqueos, permiso, R-08), descartar vencidas; `procesar_cargas`.
4. Navegación: `/administracion/`, `RutaNavegacion` y `TarjetaOpcion` en Django, "Administrar sorteos" con los dos botones, enlace del encabezado.
5. Pantallas de Django: Cargar sorteo, revisión previa, avance (HTMX), resumen, lista de cargas, descarga.
6. Pruebas de integración (sin escrituras en la revisión, AC-1.9, AC-1.10, pérdida del permiso, vencimiento) y de rendimiento SC-008.

### Fase 3 — Revisión, publicación y trazabilidad (3 días; HU-02, HU-05)

1. Origen y comparación en el panel y en Publicar (`PanelOrigen`, `ComparacionValores`); regla de datos cambiados a mano (R-10, P-02).
2. Advertencia "Se pierde un dato publicado" en `revisar_para_publicar` para versiones con origen; `RegistroCambio.origen` al publicar.
3. Historial con "Cargar desde archivo"; pruebas de AC-2.1 a AC-2.7 y AC-5.1 a AC-5.4, visibilidad pública tras publicar (SC-006).

### Fase 4 — Permisos (3 días; HU-04)

1. `CambioPermiso`, `otorgar_permiso`, `quitar_permiso` con bloqueo (RN-18); comandos de consola sobre los servicios.
2. Pantallas de Django: Administrar permisos, quitar con confirmación, autoexclusión.
3. Pruebas: AC-4.1 a AC-4.8; concurrencia de dos quitas en el CI con PostgreSQL 16 (SC-007).

### Fase 5 — API y Next.js (1,5 semanas; FR-027)

1. Operaciones de [contracts/api.md](contracts/api.md) en `cargas/api.py`, `cuentas/api.py`, `quini6` (inicio) y agregados de `resultados/api_admin.py`; matriz de acceso; `exportar_contratos` y `npm run api:tipos -w frontend`.
2. `apiServidor()` multipart; `bodySizeLimit`; componentes React con sus historias; páginas de Next.js de la entrada, cargas (Server Actions de subida y confirmación, sondeo con TanStack Query) y permisos (Server Actions, `ConfirmDialog`), y cambios en Administrar sorteos y en el panel.
3. Caddyfile (regla 1, límite del cuerpo, página 413) y `QUINI6_RUTAS_NEXT` del entorno de pruebas.

### Fase 6 — Verificación y cierre (3 días)

1. Guiones E2E `004-hu01` a `004-hu05` contra Django y detrás de Caddy contra Next.js, con y sin scripts, axe sin críticos ni graves, 360 px (SC-009); ajuste de los guiones de [003] que usan el enlace "Administración".
2. Recorrido manual de [quickstart.md](quickstart.md), incluido SC-001 (≤ 10 minutos) y SC-002 con un archivo anual real.
3. Conmutación de la pantalla 7 según [003] R-27/R-28 cuando el responsable lo indique (registro en el plan de [003]).
4. **Mantenimiento**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. "[004] …"). No incluir entradas por incluir: asegurarse siempre de que es información transversal y relevante para el proyecto que pueden aprovechar futuras features (por ejemplo: la carga escribe en resultados solo por `resultados/servicios.py` y nunca publica; `dominio/carga/` lee las tres versiones del contrato y una versión nueva del CSV exige su gramática; `OrigenVersion` y `RegistroCambio.origen` solo para administración; el trabajador `procesar_cargas` aparte de `procesar_extracciones`; el permiso de administrador se cambia solo por `cuentas.servicios` con RN-18 e historial `CambioPermiso`; `RutaNavegacion` en toda pantalla de Administración; y reemplazar la línea de Auth que dice que el admin "se otorga con `manage.py otorgar_admin|quitar_admin`").

### Ampliación (HU-06 a HU-09)

Mismas condiciones de cierre por fase (`ruff`, `pytest`, `lint`, `typecheck`, `test` y los E2E de lo construido). Orden por prioridad: HU-06, HU-07 y HU-08 (P1), después HU-09 (P2). Las fases 7 a 10 empiezan cuando el responsable aprueba P-05, P-06 y el contrato de API § 5. **P-07** está resuelta (Constitución v1.3.0).

### Fase 7 — Contratos, textos y dominio (3 días; HU-06, HU-07)

1. Aprobación del responsable: [contracts/api.md](contracts/api.md) § 5, P-05 y P-06 (P-07 ya está aprobada: Constitución v1.3.0).
2. Catálogo: claves de [contracts/mensajes.md](contracts/mensajes.md) § 6 a § 9 en `dominio/mensajes.py` y, **en el mismo cambio**, sus tablas movidas a `contracts/mensajes.md` § 6 a § 9 (la prueba de coincidencia sigue en verde).
3. `dominio/filtros_sorteos.py` y `dominio/revision_sorteo.py` con sus pruebas unitarias caso por caso (R-21, R-23).
4. Datos de prueba: `preparar_e2e` con los 120 sorteos de [contracts/comandos.md](contracts/comandos.md) § Ampliación y un generador de 1.000 sorteos para la prueba de rendimiento.

### Fase 8 — Listado, revisión y publicación en lote en Django (1 semana; HU-06, HU-07, HU-08)

1. `resultados/consultas.py`: resumen por bloque con dos consultas planas, contexto de revisión en bloque y listado filtrado y paginado (R-22).
2. `revisar_para_publicar` sobre el contexto, con la misma firma y el mismo resultado; prueba de coincidencia del listado con la publicación (SC-013) y prueba de rendimiento (NFR-009).
3. Modelos `PublicacionLote` y `BloqueLote` con su migración; `preparar_lote`, `confirmar_lote`, `procesar_bloques_lote`, `descartar_lotes_vencidos`; `publicar(origen_lote=)` y el texto del historial; `procesar_cargas` con los lotes (R-24, P-05).
4. Pantallas de Django: listado con `FiltrosSorteos`, `InsigniaRevision`, paginación, ⋮, botón y aviso del lote; confirmación, avance (HTMX) y resumen del lote; `volver` en el `BackLink`.
5. Pruebas de integración de R-30 para HU-06 a HU-08, incluidas la interrupción y la reanudación del lote, y la pérdida del permiso.

### Fase 9 — Eliminación en Django (4 días; HU-09)

1. `jugadas.servicios.eliminar_jugadas_de_concurso`, `RegistroCambioQuerySet.eliminar_de_concurso` y `resultados.servicios.eliminar_concurso` con bloqueos, "en uso" y confirmación reforzada (R-25).
2. Pruebas estructurales de las vías únicas de borrado.
3. Pantalla de confirmación y acción ⋮ "Eliminar sorteo" en Django.
4. Pruebas de AC-9.1 a AC-9.9 (sin rastro, carga conservada, visibilidad pública, número libre) y la concurrencia en el CI con PostgreSQL 16.

### Fase 10 — API, Next.js, verificación y cierre de la ampliación (1 semana; FR-041)

1. Operaciones de [contracts/api.md](contracts/api.md) § 5 en `resultados/api_admin.py`, la matriz de acceso, `exportar_contratos` y `npm run api:tipos -w frontend`.
2. Componentes React `FiltrosSorteos`, `InsigniaRevision` y `ResumenLote` con sus historias y pruebas; variantes en `ui/variantes.json`.
3. Páginas de Next.js: listado con `searchParams`, publicaciones (Server Actions preparar y confirmar, sondeo con TanStack Query, `avisar/route.ts`) y eliminación (Server Action); presupuesto de JS de [003] R-24 (`npm run lhci`).
4. Guiones E2E `004-hu06` a `004-hu09` contra Django y detrás de Caddy contra Next.js, con y sin scripts, axe y 360 px; ajuste de `admin-sorteos.spec.ts` de [003].
5. Recorrido manual de [quickstart.md](quickstart.md) § 7 a § 12, incluidos SC-010 y SC-011 con cinco archivos anuales reales.
6. Actualizar `specs/README.md` con el estado de la ampliación.
7. **Mantenimiento**: actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. "[004] …"). No incluir entradas por incluir: asegurarse siempre de que es información transversal y relevante para el proyecto que pueden aprovechar futuras features. Candidatas de la ampliación:
   - la situación de revisión se calcula con la misma evaluación por bloque que la publicación (`dominio/revision_sorteo.py`) y nunca se guarda;
   - las acciones masivas siguen el patrón preparar (instantánea) → confirmar → trabajador, y publican solo lo que se vio en la confirmación;
   - eliminar un sorteo solo por `resultados.servicios.eliminar_concurso`, la única vía de borrado del registro de cambios y de las jugadas, sin registro (RN-25, Constitución v1.3.0);
   - los listados de administración con filtros y página en la dirección, `quini6/tablas.py` y `?volver=` validado;
   - `procesar_cargas` también procesa las publicaciones en lote (si se aprueba P-05).

## Riesgos y mitigación

| Riesgo | Mitigación |
|--------|------------|
| La reconstrucción de 1.0/2.0 rechaza archivos reales | Columnas no cargadas validadas con tolerancia; P-01; si aparece un archivo real, se agrega a las pruebas |
| La revisión previa y la carga real deciden distinto | Una sola función `planificar` para las dos; prueba que compara la revisión con el resultado sin cambios intermedios |
| Un archivo parcial reemplaza datos buenos | Nunca se publica solo; datos publicados conservados (RN-11); advertencia "Se pierde un dato publicado"; comparación lado a lado |
| Carga concurrente con una edición manual o con otra carga | Transacción por archivo, `select_for_update` sobre las modalidades del sorteo, restricciones únicas parciales de [001]; prueba en PostgreSQL |
| Quedarse sin administradores | Bloqueo de todas las filas administradoras y conteo en la misma transacción, en pantalla y consola (RN-18) |
| El trabajador no corre y la carga queda En curso | Quickstart y despliegue lo incluyen; la pantalla muestra el avance y la carga se reanuda cuando el proceso arranca |
| Archivos maliciosos o enormes | Lectura estricta sin evaluar celdas; límites antes de leer el cuerpo (Django, Next.js y Caddy); descarga como adjunto con `nosniff` |
| Crecimiento de la base por los archivos | Volumen esperado bajo (≈ 1 MB por carga); revisiones no confirmadas se eliminan a los 60 minutos |
| (Ampliación) El listado se vuelve lento con 1.000 sorteos y la columna "Revisión" | Completitud con consultas planas; evaluación completa solo de lo pendiente que se muestra o filtra; prueba de rendimiento en SQLite y en PostgreSQL (R-22) |
| (Ampliación) La columna y la publicación deciden distinto | Una sola evaluación por bloque para las dos; prueba de coincidencia (SC-013, R-23) |
| (Ampliación) El lote publica algo que el administrador no vio | Instantánea por bloque en la preparación; al publicar se compara `estado` y `actualizada_en` y se vuelve a aplicar [001] RN-17 completo (RN-23 d) |
| (Ampliación) Publicar por error cientos de sorteos | Dos pasos, aviso destacado sin filtros, conteos y listas antes de confirmar; cotejo obligatorio; cada publicación es una corrección más en el historial (se puede corregir) |
| (Ampliación) Un lote largo deja cargas esperando en el mismo trabajador | Hasta 200 bloques por vuelta, alternando con los archivos pendientes (P-05) |
| (Ampliación) Eliminar el sorteo equivocado, sin vuelta atrás ni registro | Confirmación con número, fecha y efecto; número escrito a mano para los publicados o con jugadas; ⋮ en lugar de un botón visible; pruebas de "sin rastro" para que la decisión sea predecible (RN-25) |
| (Ampliación) Una eliminación parcial deja datos huérfanos | Una transacción con bloqueos; FK `PROTECT` como red de seguridad; prueba que compara las tablas antes y después |
| (Ampliación) Otra parte del código empieza a borrar el registro de cambios o jugadas | Un único método de borrado y pruebas estructurales que exigen que solo lo llame `eliminar_concurso` |

## Seguimiento de complejidad (Complexity Tracking)

| Complejidad agregada | Por qué se necesita | Alternativa más simple descartada porque |
|----------------------|---------------------|------------------------------------------|
| Proceso trabajador nuevo `procesar_cargas` | FR-017 (avance, irse y volver) y lotes de hasta 20 archivos que no caben en el tiempo de una solicitud | Dentro de la solicitud: riesgo de tiempo de espera con lotes grandes; en `procesar_extracciones`: la carga esperaría detrás de extracciones de horas (R-07) |
| App nueva `cargas` y paquete `dominio/carga/` | Convención "una app por módulo" y reglas puras sin Django | Dentro de `extracciones`: rompe [002] RN-41; dentro de `resultados`: mezcla la lectura de archivos con las reglas de [001] (R-01) |
| Tres gramáticas del contrato | FR-008 exige aceptar 1.0, 2.0 y 3.0 | Aceptar solo 3.0 contradice la spec (R-02) |
| Componente `RutaNavegacion` | AC-3.5 pide varios niveles y [003] solo tiene el regreso de un nivel | `BackLink` no muestra "Administración › Administrar sorteos › Cargar sorteo" (R-16) |
| (Ampliación) Modelos `PublicacionLote` y `BloqueLote` | RN-23 d exige publicar solo lo que se vio en la confirmación, y FR-037 el avance y el resumen fuera de la solicitud | Firmar solo un resumen de las versiones no permite saber cuáles cambiaron; publicar dentro de la solicitud no escala a 500 sorteos (R-24) |
| (Ampliación) Una vía de borrado en un registro de solo agregado (`eliminar_de_concurso`) | RN-24 y RN-25: eliminar un sorteo completo sin registro | Borrado lógico, descartado por la decisión del responsable; `CASCADE` en las FK, que permitiría borrar por cualquier camino (R-25) |
| (Ampliación) **Excepción del Principio IX** (v1.3.0): eliminación de un sorteo publicado sin registro | Decisión expresa del responsable (clarify 26/11/2026, RN-25), formalizada en la Constitución v1.3.0 (P-07) | Conservar un registro mínimo o una copia de los valores publicados, que el responsable descartó |
| (Ampliación) **Excepciones de los Principios III y IV** (v1.3.0): eliminación de las jugadas de otros usuarios sin aviso | Decisión expresa del responsable (D-05, enmienda de [001] RN-08), formalizada en la Constitución v1.3.0 (P-07) | Conservarlas sin sorteo y volver a compararlas si se carga de nuevo, que el responsable descartó |

## Puntos a confirmar con el responsable

Todos **aprobados el 25/11/2026** con la recomendación de [research.md](research.md) § "Puntos que requieren confirmación del responsable", junto con el contrato [contracts/api.md](contracts/api.md):

- **P-01** — Reconstrucción de las versiones 1.0 y 2.0 del contrato tal como la tabla de R-02, aceptando además `Sin determinar` en `se_acumula_segun_fuente` e `importe_trasladado`, que no se cargan.
- **P-02** — El panel muestra la procedencia del archivo solo para los datos que conservan el valor del archivo.
- **P-03** — Textos ‡ de [contracts/mensajes.md](contracts/mensajes.md) con la redacción propuesta.
- **P-04** — Proceso nuevo `procesar_cargas` en el despliegue.

**Ampliación — aprobados el 26/11/2026** (detalle y alternativas en [research.md](research.md) § "Puntos que requieren confirmación del responsable (ampliación)"), junto con [contracts/api.md](contracts/api.md) § 5:

- **P-05** (aprobada) — El trabajador `procesar_cargas` también procesa las publicaciones en lote (sin proceso nuevo).
- **P-06** (aprobada, incluidos los cuatro textos de la tabla por modalidad) — Textos ‡ de [contracts/mensajes.md](contracts/mensajes.md) § 6 a § 9.
- ~~**P-07** — Enmienda de la Constitución v1.3.0 para la eliminación sin registro y la de jugadas.~~ **Aprobada y aplicada el 26/11/2026** (Principios III, IV y IX).

## Próximo paso

`/speckit-tasks` para agregar a `tasks.md` las tareas de las fases 7 a 10 (las de las fases 0 a 6 ya existen). Antes o en paralelo, conviene que el responsable apruebe P-05, P-06 y el contrato de API § 5 (P-07 ya está aprobada).
