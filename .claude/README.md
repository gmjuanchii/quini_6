# Harness de QUINI_6

Cómo está armado el entorno de trabajo del agente de IA y dónde va cada cosa. El proyecto se
desarrolla con **SDD + GitHub Spec Kit**: la spec aprobada autoriza, el plan decide y las tareas
ordenan.

## Capas

| Capa | Archivo | Qué contiene | Se carga |
|------|---------|--------------|----------|
| Reglas de producto | `.specify/memory/constitution.md` | Principios no negociables (qué es y qué no es QUINI_6) | La leen los comandos `/speckit-*` y `qa-reviewer` |
| Memoria técnica | `CLAUDE.md` | Decisiones técnicas transversales vigentes, con su spec `[NNN]` | Siempre, en cada sesión y cada agente |
| Estado del producto | `specs/README.md` | Qué feature está entregada, en curso o pendiente | A pedido |
| Autorización | `specs/NNN-*/` | spec, plan, research, data-model, contratos, tareas y quickstart | Por feature |
| Patrones de pantalla | `ui/patrones.md` | Composiciones aprobadas | Antes de tocar una pantalla |
| Procedimientos | `.claude/skills/` | Flujos repetibles: `/speckit-*`, `ejecutar-local`, `publicar-cambios` y guías de estilo | Cuando se invocan |
| Roles | `.claude/agents/` | `backend-engineer`, `frontend-engineer`, `qa-reviewer` | Los delega la sesión principal |
| Controles automáticos | `.claude/hooks/` + `.claude/settings.json` | `ruff` al editar Python y permisos del proyecto | Siempre |

Precedencia ante un conflicto: constitución > `CLAUDE.md` > specs aprobadas > `ui/patrones.md` >
skills > agentes.

## Flujo de una feature

```
/speckit-specify ─► /speckit-clarify ─► /speckit-plan ─► /speckit-tasks ─► /speckit-analyze
   (rama NNN-…)                                                                 │
                                                                                ▼
                                   /speckit-implement (la sesión principal orquesta)
                                   ├─ backend-engineer   tareas de dominio, API y pruebas de Python
                                   ├─ frontend-engineer  tareas de plantillas, Next.js y E2E
                                   └─ qa-reviewer        al cerrar cada fase o historia
                                                                                │
                      ejecutar-local + quickstart.md (prueba a mano del responsable)
                                                                                │
                                      qa-reviewer (feature completa) ─► /publicar-cambios
```

Las reglas de la orquestación están en `CLAUDE.md` § Agentes.

## Controles automáticos

- **Hook `ruff_al_editar.py`** (`PostToolUse` en `Edit|Write`): corre `ruff check` sobre cada `.py`
  editado y le devuelve los errores al agente para que los corrija en el momento. Si no encuentra
  ruff, no hace nada.
- **Permisos** (`settings.json`, versionado):
  - *allow*: las verificaciones de siempre (`git status`/`diff`/`log`, `ruff`, `pytest`, `lint`,
    `typecheck`, `test`), sin pedir confirmación.
  - *ask*: confirmar antes de editar la constitución, las fichas de las fuentes y el contrato del
    CSV, que solo cambian con una spec aprobada.
  - *deny*: leer o editar `.env`, `git push --force` y `commit --no-verify`.
- Los permisos personales van en `.claude/settings.local.json`, que no se versiona.

## Dónde va algo nuevo

| Si es… | Va en… |
|--------|--------|
| Una regla de producto (qué se permite o se prohíbe a los usuarios) | La constitución, con `/speckit-constitution` y aprobación |
| Una decisión técnica que van a necesitar las features futuras | `CLAUDE.md`: una línea con `[NNN]` (paso final de cada `plan.md`) |
| Un detalle de una sola feature o el porqué de una decisión | `specs/NNN-*/plan.md` o `research.md` |
| Un procedimiento que se repite | Una skill en `.claude/skills/` |
| Una regla que se puede comprobar con código | Una prueba estructural o un hook, no un texto |
| Un rol con alcance y herramientas propias | Un agente en `.claude/agents/` |

`CLAUDE.md` se carga completo en cada sesión: cuanto más corto, más se respeta cada regla. Lo que
sobra ahí, se mueve a la spec, a una skill o a una prueba.
