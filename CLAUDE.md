# QUINI_6 — memoria técnica

Web pública e informativa del Quini 6 (Argentina): resultados, premios y estadísticas sin registro; los usuarios con cuenta siguen sus jugadas comparadas con los resultados oficiales.

**Precedencia**: `.specify/memory/constitution.md` (reglas de producto) > este archivo > specs aprobadas (`specs/NNN-*/`, estado en `specs/README.md`) > `ui/patrones.md` > skills. Si una skill contradice una regla del proyecto, gana la regla y se informa el conflicto. El porqué de cada decisión está en `specs/*/plan.md` y `research.md`; `[NNN]` indica la spec de origen.

## Stack
- Django 5.2 LTS + Python 3.12 (dominio, API v1, plantillas mientras dure la convivencia) + [003] Next.js 16 / React 19 en `frontend/` (componentes de servidor por defecto, Server Actions, shadcn/ui; TanStack Query solo para datos en vivo).
- Dependencias cerradas. Python: `Django`, `gunicorn`, `whitenoise`, `django-ninja`, `psycopg[binary]`, `sentry-sdk`; dev: `pytest`, `pytest-django`, `ruff`. Node: las de los `package.json` de `ui/`, `frontend/` y `e2e/`. **No agregar otras** sin justificarlo en el plan.
- BD: PostgreSQL 16 en producción y en el entorno paritario (`docker compose up -d db`); SQLite en `pytest` y E2E (`QUINI6_DB_NAME` vacía → SQLite; `QUINI6_DB_SQLITE=e2e.sqlite3`). Sin funciones exclusivas de un motor.
- Configuración por variables `QUINI6_*` (lector propio de `.env` en `settings.py`).
- [003] Estructura: `ui/` (`tokens.css`, `variantes.json`, `base.css`, `dominio.css`, `fuentes/`; común a Django y Next.js; `tokens.css` manda salvo que haya un archivo de Figma vigente), `frontend/`, `e2e/` (Playwright), `contratos/` (generados con `manage.py exportar_contratos`, versionados y verificados por `pytest`), `infra/` (Caddyfile, página "no disponible").

## Arquitectura y datos
- Una app Django por módulo (`cuentas`, `resultados`, `jugadas`, `estadisticas`, `extracciones`, `cargas`, [006] `simulaciones`, sin modelos ni escrituras): estado en `servicios.py`, lecturas en `consultas.py`. Vistas: cargan datos → llaman al dominio → renderizan.
- Reglas de negocio en `dominio/`: funciones puras sin Django; errores como valores, no excepciones.
- Resultados como versiones inmutables por bloque (`VersionNumeros`, `VersionPremios`) + `RegistroCambio` de solo agregado. Comparaciones, estadísticas y situación de revisión **no se guardan**: se calculan en cada consulta.
- [004][005] Todo lo que evalúa un sorteo (situación de revisión RN-22, lote, publicación individual, resumen de modalidades, dato de la entrada de Administración, `listo_para_avanzar`) usa **la misma evaluación por bloque**: `dominio/revision_sorteo.py` + `servicios.evaluar_versiones` sobre `consultas.contextos_revision` / `conteo_revision`. Si el dato de la entrada falla, la opción se muestra sin él y el error se registra.
- [006] Toda evaluación de una combinación contra un sorteo (jugada o simulación) pasa por `dominio.comparacion.comparar_jugada`; nadie reimplementa reglas de premios. [001] RN-33 ya no corta por fecha (RN-11): `FECHA_VIGENCIA_REGLAS` solo rige la extracción de [002].
- [006] Lectura masiva de lo publicado: `resultados.consultas.datos_publicados(desde, hasta)` (solo versiones `PUBLICADA`, cantidad de consultas fija). `comparar_jugada` **no** filtra categorías vacantes (devuelve el importe 0): quien liste premios decide; la Simulación las descarta con `dominio.simulacion._vacante` (RN-12).
- Importes siempre `Decimal` / `DecimalField(16,2)`; nunca `float`.
- [001] Una jugada guarda las modalidades elegidas (`Jugada.modalidades`, RN-05): todo lo que la compare pasa `jugada.modalidades_elegidas` a `comparar_jugada` / `cambio_por_correccion`. Registrar exige `consultas.admite_jugadas_nuevas` (fecha de hoy o posterior); editar y eliminar, `admite_jugadas`. `Jugada.costo` se conserva, pero no se pide ni se muestra (RN-09 suspendida).
- [002] Un dato de fuente usa el tipo `Dato` (`dominio/extraccion/tipos.py`: valor · "No disponible" · "No corresponde" · "Sin determinar"), guardado en JSON con su estado explícito: nunca `null`→0. Todo valor calculado o corregido lleva su marca (`DatoConsolidado.calculo`) y no se presenta como publicado, salvo la excepción [004] D-01.
- [004] Acciones masivas: preparar (instantánea por elemento) → confirmar → trabajador; una transacción por elemento y solo sobre lo que se vio en la confirmación (`resultados/lotes.py`).
- [004] Un sorteo se elimina **solo** con `resultados.servicios.eliminar_concurso`, única vía de borrado de `RegistroCambio` y de las jugadas (D-05, RN-24, RN-25; pruebas estructurales en `tests/unit/carga/test_estructura_004.py`).

## Seguridad y sesión
- `cuentas.Usuario` con correo como identificador; bloqueo propio (5 fallos → 15 min); sesión de 30 min de inactividad; `no-store` en páginas privadas. `django.contrib.admin` **deshabilitado**.
- Jugadas siempre filtradas por `usuario=request.user` (404 idéntico si es ajena o no existe).
- Admin = booleano + `administrador_requerido`. [004] El permiso cambia solo con `cuentas.servicios.otorgar_permiso` / `quitar_permiso` (pantalla y `manage.py otorgar_admin|quitar_admin`): nunca deja cero administradores (RN-18) y cada cambio queda en `CambioPermiso`.
- [001] Contraseña de cuenta nueva (NFR-005): reglas en `dominio/contrasena.py`, repetidas solo para marcar la lista en `static/js/ui.js` y `frontend/src/lib/contrasena.ts`; los tres cambian juntos, con los mismos casos de prueba. Ingresar no las aplica.
- [003] `SESSION_ENGINE = "quini6.sesiones"`: una sesión no modificada solo renueva su vencimiento, para que las solicitudes simultáneas de Next.js no borren un aviso; no volver al almacén de Django sin resolver esa carrera.

## API y convivencia Django / Next.js [003]
- API v1 (`/api/v1/`, Django Ninja, `quini6/api.py`): **contrato primero** (`specs/003-…/contracts/api.md`); Problem Details con errores por campo y claves del catálogo; `@nivel("P"|"U"|"A")`; importes y porcentajes como cadena decimal; fecha y hora con `-03:00`; `Dato` con estado explícito; nombres de esquema únicos entre módulos. Tras cambiarla: `manage.py exportar_contratos` + `npm run api:tipos -w frontend`.
- Mismo origen sin CORS: Next.js reenvía la sesión de Django (`apiServidor()`, cuerpo completo y `Content-Length`) y **nunca decide permisos**; cada operación de la API autoriza.
- Caddy reparte las rutas con `QUINI6_RUTAS_NEXT` (vuelve a Django si Next.js no responde); los formularios de Django llevan `?_interfaz=django` (`{% accion_formulario %}`). Conmutar o revertir una pantalla = cambiar la variable y recargar Caddy.
- Mientras una pantalla conviva en ambas, cada componente tiene el **mismo marcado, rol y nombre accesible** en Django y React (menús con `<details>`, no Radix), para que un mismo guion E2E sirva en ambas. Al retirar sus plantillas puede usar Radix si sigue funcionando sin scripts.
- Formularios: `clave_idempotencia` / `Idempotency-Key`; sesión vencida → token `pendiente` firmado y "Volver al formulario"; validación previa con los mismos textos del servidor; estado "…ando…" en el botón. [006] Las consultas `GET` sin efectos (Simulación) no llevan validación previa en el cliente: la llevan solo los formularios que escriben (excepción aprobada el 13/12/2026).
- Avisos = mensajes de Django en la sesión, compartidos por `GET/POST /api/v1/avisos/`. Una página de Next.js no agrega avisos mientras se dibuja: redirige a un `…/avisar/route.ts`. Toda redirección de un manejador de ruta es **relativa**.
- Presupuesto de JS (R-24): privadas ≤ 200 kB comprimidos; públicas, lo mínimo sobre el piso de Next.js (≈ 130 kB); lo pesado, bajo demanda. Medir con `npm run lhci -- --base <enrutador> --ingreso <Django directo>`.

## Interfaz [003][005]
- Antes de tocar una pantalla, leer `ui/patrones.md`. Si un elemento no encaja en ningún patrón, proponer el patrón y esperar su aprobación.
- Toda página funciona **sin scripts** (NFR-007); los scripts solo mejoran. Lo que solo muestran los scripts (Alpine `x-show`) lleva `x-cloak`.
- Solo tokens semánticos de `ui/tokens.css` y variantes de `ui/variantes.json` (`{% clases %}` / `cva`); ninguna plantilla usa `style="…"`. Iconos de `contracts/componentes.md` § 2, siempre con texto.
- Textos: catálogo único en `dominio/mensajes.py` (`{% msg %}` / `mensaje()` / `msg()`); ningún texto visible literal y los rótulos migrados no cambian de redacción. Con cantidad: `‹clave›` + `‹clave›_uno` (`{% msg_cantidad %}` / `msgCantidad()`). El catálogo usa espacio sin corte en "N.º ‹n›", "‹n› MB" y "Página ‹n› de ‹m›": las pruebas lo normalizan (`tests.contrato_mensajes.normalizar`; en Testing Library, `.replace(/ /g, " ")`).
- Formatos es-AR con los filtros `fecha_ar`, `pesos`, `dos_digitos`, `porcentaje_ar` y `lib/formato.ts` (casos compartidos en `contratos/formatos-casos.json`); sin i18n ni `.po`.
- `PageHeader` primero (`{% encabezado_pagina %}` / `page-header.tsx`): la ruta, "Volver" y el `h1` salen de la misma lista de niveles, y un destino tiene un solo nombre. Bajo `/administracion/`, además `RutaNavegacion`.
- Como mucho **un botón principal por pantalla** (en el panel, uno por bloque si la API dice `listo_para_avanzar`); todo botón lleva `data-variante`; "Cancelar" es secundario y va antes de la acción.
- Listados: `Filtros` (en `fieldset`, "Aplicar filtros", nunca envío automático; filtros y página en la dirección, validados en una función pura) → `BarraResultados` → tabla (el primer dato enlaza al detalle) → `Pagination` numerada. `?volver=` se valida con `quini6.navegacion.ruta_volver` / `lib/volver.ts`.
- Un único `StatusBadge`/`Insignia` (estados en `ui/patrones.md` § 4.5; `texto|insignia:clase` / `insigniaDeClase()`).
- Los componentes que envuelven contenido se usan con `{% componente "ui/_….html" %}…{% endcomponente %}`; sus parámetros opcionales no se heredan de la página y los `include` de `ui/_boton.html` van con `only`.
- Acciones por fila: menú ⋮ con `<details class="menu-acciones">`; eliminar = confirmación GET + POST → 303 con mensaje, solo si ningún proceso usa la entidad.
- Fechas del usuario con `<input type="date">`; el dominio acepta `AAAA-MM-DD` y `dd/mm/aaaa`. **No usar `showPicker()`** al hacer clic (D-27). [006] Al volver a dibujar un formulario con errores, una fecha válida va al campo en `AAAA-MM-DD` (`quini6.fechas.valor_iso` / `aIso`): el navegador descarta otro formato y el valor se pierde.
- [006] Una página cuyo resultado depende de una consulta en la dirección lleva `noindex` (`{% block meta %}` de `base.html` / `generateMetadata`); sin consulta, se indexa.
- [005] Tipografía autoalojada en `ui/fuentes/` (`preload` solo de ese archivo); **nunca `next/font`** ni una CDN.
- Gráficos en SVG generado en el servidor, sin bibliotecas de gráficos.
- Desde 360 px, contraste AA, ambos temas. Antes de cerrar una tarea con interfaz, revisar capturas a 360 px y a 1280 px.

## Extracciones [002]
- Trabajador `manage.py procesar_extracciones` con la base como cola: **una sola instancia**; reanuda lo que quedó en curso.
- Fuentes F1–F3 solo con `urllib` + `html.parser`; fichas inmutables en `extracciones/fuentes/fichas.py` (cambiarlas exige spec); los intérpretes solo extraen textos y el dominio los interpreta. Prioridad en `ORDEN_FUENTES`.
- Una consulta cada 2 s por sitio (`INTERVALO_SEGUNDOS`, constante, no configurable); sin reintentos ni evasión ante 403/429/anti-robots; espera máxima de 10 s.
- El CSV es un contrato (`specs/002-…/contracts/csv.md`, v3.0): solo se agregan columnas al final; quitar o cambiar una exige aprobación y sube la versión. La extracción nunca escribe en `resultados` ni `jugadas` (prueba estructural de imports).
- La extracción nombra las modalidades con `nombre_modalidad` ("Tradicional", "Pozo Extra"…), distinto de `Modalidad.nombre`.

## Cargas de CSV [004]
- `dominio/carga/` puro + app `cargas`; escribe en resultados **solo** por `resultados/servicios.py`, siempre en Borrador u Observado: **nunca publica**. `dominio.carga.planificacion.planificar` es la única función que decide.
- `dominio/carga/gramaticas.py` lee el CSV 1.0, 2.0 y 3.0 por su encabezado exacto; una versión nueva exige su gramática y sus muestras en `tests/cargas_muestras.py`.
- `OrigenVersion` y `RegistroCambio.origen` son solo para administración: ninguna consulta pública los lee (P-02).
- Trabajador `manage.py procesar_cargas` (una sola instancia, aparte del de extracciones): cargas y publicaciones en lote, un archivo por transacción.
- Límites en `dominio/carga/limites.py` (MiB binarios): middleware `quini6.limite_cuerpo` (último de `MIDDLEWARE`), Caddy `request_body max_size 53MiB` (**nunca `MB`**), Next.js `bodySizeLimit: "53mb"`; desde Next.js, Server Action con `llamarApiMultipart()`.

## Pruebas
- Nunca consultan internet: `tests/extraccion_falsos.py` (`ClienteHttpFalso` sobre `tests/fixtures/fuentes/`). Servidor de fuentes de prueba: `python -m tests.fuentes_prueba.servidor --escenario <nombre>` con `QUINI6_FUENTE_F1_URL`/`F2`/`F3` (vacías = sitios reales).
- E2E: un guion por historia con `getByRole`/`getByLabel` y textos del catálogo; axe sin incidencias críticas ni graves; sin desplazamiento horizontal a 360 px; corre contra Django y, detrás de Caddy, contra Next.js (`E2E_RUTAS_NEXT`).
- Docstrings y pruebas citan los IDs de la spec (FR-, RN-, AC-, NFR-, R-).
- Antes de dar algo por terminado: `ruff` (py312, línea 100, reglas E F I B UP) limpio y `pytest` en verde; en `frontend/`, además `lint`, `typecheck` y `test`.

## Ejecución y verificación
- Probar en local: skill `ejecutar-local` (arranca, reinicia o detiene Django, los dos trabajadores y Tailwind; no arrancar procesos a mano). Primera instalación (venv, `.env`): `README.md`.
- Next.js y Caddy (la skill no los cubre): `specs/003-…/quickstart.md` § 2.
- Verificar: `pytest`, `ruff check .`, `npm run lint -w frontend`, `npm run typecheck -w frontend`, `npm run test -w frontend`, `npm run e2e`.
- Verificación manual por escenarios: `specs/*/quickstart.md`.

## Skills
- `frontend-design`: solo para proponer la dirección visual o un patrón nuevo, pensando en una aplicación de datos clara, no en una landing.
- `web-design-guidelines`: auditoría obligatoria de los archivos de interfaz cambiados antes de cerrar una tarea.
- `react-best-practices`: en `frontend/`, respetando el presupuesto de JS (R-24) y los componentes de servidor por defecto.
- `api-design-principles`: solo al diseñar o revisar contratos de la API en `/speckit-plan`; mandan `contracts/api.md` y las convenciones vigentes.
- `ponytail`: para lógica y backend; no se aplica a decisiones de presentación, donde manda el patrón de `ui/patrones.md` aunque requiera más marcado o un componente de shadcn/ui en lugar de un control nativo.

## Agentes (`.claude/agents/`)
- En `/speckit-implement`, la sesión principal **orquesta y no implementa**: delega cada tarea de `tasks.md` según sus archivos, a `backend-engineer` (`dominio/`, `quini6/`, apps, `tests/`) o a `frontend-engineer` (`templates/`, `static/`, `estilos/`, `ui/`, `frontend/`, `e2e/`). Le pasa la ruta de la feature, los IDs de las tareas y lo que dejó la tarea anterior.
- En paralelo, solo las tareas `[P]` sin archivos en común; `dominio/mensajes.py`, `contratos/` y las migraciones, nunca en paralelo.
- Solo la sesión principal marca `[X]` en `tasks.md`, después de recibir el informe `TERMINADO`.
- Al cerrar cada fase o historia, `qa-reviewer`; con `CAMBIOS REQUERIDOS`, cada hallazgo vuelve al agente que lo hizo, y después se revisa de nuevo. Antes de `/publicar-cambios`, `qa-reviewer` revisa la feature completa (`git diff main...HEAD`).
- Los agentes no hablan con el responsable: un informe `BLOQUEADO` trae la pregunta, y la sesión principal la hace con `AskUserQuestion`, sin suponer la respuesta.
- Fuera de `/speckit-implement` (un arreglo de una línea, la spec, el plan), la sesión principal trabaja sola.

## Spec-kit
- Antes de ejecutar el flujo de `/speckit-specify`, SIEMPRE ejecuta primero el hook `before_specify` (skill `speckit-git-feature`) para crear la rama de la feature, y espera su resultado antes de crear la spec.
- Tras completar `/speckit.specify`, verifica con `git branch --show-current` que estamos en la rama `NNN-nombre-feature` y no en `main`. Si no es así, avísame antes de continuar.
- Al ejecutar `/speckit-plan`, SIEMPRE incluye en `plan.md`, como último paso de la fase final, un paso de mantenimiento: “Actualizar `CLAUDE.md` con las decisiones de diseño y convenciones nuevas de esta feature, una línea por decisión, con referencia a la spec (p. ej. ‘[003] ...’). No incluyas entradas por incluir, asegúrate siempre de que es información transversal y relevante para el proyecto que pueden aprovechar futuras features.”
