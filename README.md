# QUINI_6

Web pública e informativa del **Quini 6** (Argentina): consulta de resultados, premios y estadísticas sin registro, y seguimiento de las jugadas personales —comparadas con los resultados oficiales— para quienes tienen cuenta.

> QUINI_6 **no es una plataforma de apuestas**: no vende cartones, no permite jugar ni procesa pagos. Una jugada cargada representa una que la persona ya hizo por fuera de la aplicación (Constitución, principio V).

## Qué ofrece

- **Consulta pública**: sorteos con sus números y premios por modalidad (Tradicional, La Segunda, Revancha, Siempre Sale y Premio Extra) y estadísticas de frecuencia.
- **Cuentas y jugadas**: cada persona registra sus jugadas y ve los aciertos contra los resultados oficiales.
- **Administración**: carga de sorteos desde CSV con revisión previa, versiones inmutables por bloque, registro de cambios, publicación individual o en lote y gestión de permisos.
- **Extracción histórica**: recupera sorteos pasados de tres fuentes externas, consolida los datos con su estado explícito y los exporta en CSV.

## Tecnología

| Capa | Herramientas |
|------|--------------|
| Dominio, API y plantillas | Python 3.12, Django 5.2 LTS, Django Ninja (`/api/v1/`) |
| Interfaz nueva | Next.js 16, React 19, shadcn/ui, Tailwind CSS 4 |
| Base de datos | PostgreSQL 16 (producción) · SQLite (desarrollo y pruebas) |
| Enrutador | Caddy: decide si cada ruta la atiende Django o Next.js |
| Pruebas | pytest, Vitest, Playwright + axe, Lighthouse CI, ruff, ESLint |

Toda página funciona **sin JavaScript**; los scripts solo mejoran la experiencia.

## Estructura

```
dominio/        Reglas de negocio puras (sin Django)
quini6/         Configuración, API v1, sesiones y utilidades comunes
cuentas/ resultados/ jugadas/ estadisticas/ extracciones/ cargas/   Apps de Django
templates/ static/ estilos/   Interfaz de Django
frontend/       Interfaz en Next.js
ui/             Sistema de diseño común (tokens, variantes, patrones, tipografía)
contratos/      OpenAPI, catálogo de mensajes y casos de formato (generados)
e2e/            Recorridos de punta a punta con Playwright
infra/          Caddyfile y páginas de contingencia
specs/          Especificaciones, planes y tareas de cada feature
tests/          Pruebas unitarias, de integración y de API
```

## Puesta en marcha (Windows / PowerShell)

Requisitos: Python 3.12, Node 24 y, opcionalmente, Docker (para PostgreSQL y Caddy).

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env          # completar los valores; .env nunca se versiona
python manage.py migrate
npm ci; npm run css                  # estilos de Django
python manage.py runserver           # http://127.0.0.1:8000/
```

Procesos opcionales, cada uno en su propia terminal:

```powershell
python manage.py procesar_extracciones   # trabajador de la extracción histórica (una sola instancia)
python manage.py procesar_cargas         # trabajador de cargas CSV y publicaciones en lote (una sola instancia)
npm run dev -w frontend                  # Next.js en http://localhost:3000
docker compose up -d db                  # PostgreSQL 16 (completar QUINI6_DB_* en .env)
docker compose up -d proxy               # Caddy en http://localhost:8080
```

Para otorgar el permiso de administrador a una cuenta:

```powershell
python manage.py otorgar_admin <correo>
```

## Pruebas y calidad

```powershell
pytest                                   # unitarias, integración y API
ruff check .
npm run lint -w frontend; npm run typecheck -w frontend; npm run test -w frontend
npm run e2e                              # Playwright
```

La integración continua (`.github/workflows/ci.yml`) corre `pytest` contra SQLite y PostgreSQL.

## Cómo se desarrolla

El proyecto sigue **Spec-Driven Development** con GitHub Spec Kit: nada se implementa sin una especificación, un plan y tareas aprobados.

- Reglas de producto: [.specify/memory/constitution.md](.specify/memory/constitution.md)
- Estado de cada feature: [specs/README.md](specs/README.md)
- Decisiones técnicas vigentes: [CLAUDE.md](CLAUDE.md)
- Patrones de pantalla: [ui/patrones.md](ui/patrones.md)
- Harness del agente de IA (agentes, skills, hooks y permisos): [.claude/README.md](.claude/README.md)
- Verificación manual por escenarios: `specs/*/quickstart.md`

| Feature | Contenido |
|---------|-----------|
| [001](specs/001-quini6-mvp/spec.md) | MVP: consulta pública, cuentas, jugadas y administración de sorteos |
| [002](specs/002-extraccion-historica-csv/spec.md) | Extracción histórica desde tres fuentes y exportación CSV |
| [003](specs/003-modernizacion-ui-ux/spec.md) | Modernización visual y convivencia Django / Next.js |
| [004](specs/004-administracion-carga-csv/spec.md) | Carga de sorteos desde CSV y administración de permisos |
| [005](specs/005-sistema-diseno-patrones/spec.md) | Sistema de diseño y patrones de pantalla |

Código, nombres y textos visibles en español de Argentina.
