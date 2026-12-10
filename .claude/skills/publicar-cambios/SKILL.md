---
name: publicar-cambios
description: Cierra una feature ya probada a mano. Hace el commit de los cambios de la rama actual con un mensaje acorde, sube la rama al remoto, la fusiona en main y sube main. Usar solo cuando el usuario escribe /publicar-cambios.
disable-model-invocation: true
argument-hint: "[nota opcional para el mensaje del commit]"
---

# Integrar la rama de una feature en main

Cuatro pasos, siempre en este orden y sin saltear ninguno: **commit → subir la rama → merge a
`main` → subir `main`**. Si un paso falla, pará ahí, contá qué pasó y no sigas con el siguiente.

Usá la herramienta Bash.

Nota del usuario para el mensaje del commit (puede estar vacía): $ARGUMENTS

Si hay nota, tomala en cuenta, pero sin copiarla tal cual si no describe bien los cambios.

## 0. Comprobaciones previas (no cambian nada)

```bash
git branch --show-current
git status --short
git fetch origin
git log --oneline main..HEAD
```

Pará y avisale al usuario si:

- **La rama es `main`** o no hay rama (HEAD separado): esta skill integra una rama de feature, no
  trabaja sobre `main`. Ofrecé crear una rama con los cambios.
- **No hay nada que integrar**: ni cambios sin commit ni commits en `main..HEAD`.
- **Hay archivos que no deberían versionarse** entre los cambios: `.env`, credenciales, claves,
  bases (`*.sqlite3`), registros (`*.log`), capturas o volcados de pruebas. Nombralos y preguntá;
  nunca los agregues por las tuyas.

Después, una verificación rápida (las reglas del proyecto piden `ruff` limpio y, en `frontend/`,
`lint` y `typecheck`):

```bash
.venv/Scripts/ruff check .
# Solo si hay cambios en frontend/ (en el commit nuevo o en main..HEAD):
npm run lint -w frontend
npm run typecheck -w frontend
```

Si algo falla, pará y mostrá el error. No corras `pytest` completo (tarda más de 10 minutos):
el usuario ya probó a mano. En el informe final aclarás que no se corrió.

## 1. Commit

Si no hay cambios sin commit, salteá este paso (la rama ya trae sus commits).

1. Leé lo que cambió para escribir el mensaje: `git diff --stat`, `git diff`, los archivos nuevos
   (`git status --short` con `??`) y, si la rama ya tiene commits, `git log main..HEAD`.
2. Escribí el mensaje con el estilo del repositorio (`git log --format=%s -10` para ver ejemplos):
   - **Asunto**: `tipo(ámbito): resumen`, en español de Argentina y en minúscula, hasta ~72
     caracteres. Tipos: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`. El ámbito es la app o la
     zona (`cuentas`, `resultados`, `estadisticas`, `skills`…).
   - **Cuerpo**: de 1 a 4 párrafos cortos, con líneas de hasta ~78 caracteres. Qué cambia para quien
     usa la aplicación, las decisiones que vale la pena recordar (con los IDs de la spec, como
     `[001] NFR-005`) y cualquier cambio de contrato, API o configuración. Nada de listar archivos.
   - **Cierre**: la línea de atribución que indique el sistema para los commits (por ejemplo
     `Co-Authored-By: …`), si hay una.
3. Hacé el commit:

```bash
git add -A
git commit -F - <<'EOF'
tipo(ámbito): resumen

Cuerpo…

Co-Authored-By: …
EOF
```

Nunca uses `--no-verify` ni `--amend`. Si un hook falla, corregí la causa y hacé el commit de nuevo.

## 2. Subir la rama

```bash
git push -u origin <rama>
```

Nunca `--force`. Si el remoto rechaza la subida porque la rama de allá tiene commits que no están acá,
pará y contáselo al usuario.

## 3. Merge a main

```bash
git checkout main
git pull --ff-only origin main
git merge --no-ff <rama> -m "Merge rama <rama>: <qué trae, en pocas palabras>" -m "Co-Authored-By: …"
```

- El merge es siempre `--no-ff`, para que la feature quede como un bloque en la historia, como las
  anteriores (`git log --oneline --graph -6`).
- Si `git pull --ff-only` falla, el `main` local tiene commits que no están en el remoto: pará y
  contáselo al usuario.
- **Si hay conflictos**, ejecutá `git merge --abort` y `git checkout <rama>`, nombrá los archivos en
  conflicto y preguntá cómo seguir. No los resuelvas por las tuyas.

## 4. Subir main

```bash
git push origin main
git status -sb
git log --oneline --graph -4
```

`git status -sb` debe mostrar `## main...origin/main`, sin `ahead` ni `behind`. Nunca `--force`.

## Informe final (corto)

- El commit: hash y asunto (o "sin commit nuevo", si la rama ya los traía).
- La rama subida al remoto.
- El merge: hash, y que `main` quedó igual al remoto.
- Las verificaciones que se corrieron y que `pytest` completo no se corrió.
- Que quedaste en `main`. La rama de la feature no se borra.

Si el `pull` del paso 3 trajo cambios de otros y la aplicación corre en local, sugerí volver a
ejecutar la skill `ejecutar-local`.
