# Quickstart — Simulación de una combinación contra el histórico

**Feature**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md) · **Contratos**: [api.md](contracts/api.md), [mensajes.md](contracts/mensajes.md), [patrones.md](contracts/patrones.md) · **Datos**: [data-model.md](data-model.md)

Guía para comprobar la feature de punta a punta: verificaciones automáticas (§ 2), escenarios manuales por historia (§ 3, observables en la interfaz, Const. VI) y medición (§ 4).

---

## 1. Preparación

1. Instalación inicial según `README.md` (venv, `.env`, `npm install`).
2. Datos de prueba: `python manage.py preparar_e2e` (incluye el escenario de 006: sorteos de 2015 y 2025 que cubren cada regla de premios, una categoría vacante, un premio sin importe publicado, una modalidad "En revisión", una en Borrador y un sorteo con Premio Extra sin sus tres extracciones; [research R-12](research.md)).
3. Django y los trabajadores: skill `ejecutar-local` (http://127.0.0.1:8000).
4. Next.js y Caddy: [003] `quickstart.md` § 2, con `/simulacion*` en `QUINI6_RUTAS_NEXT` para probar la interfaz nueva.

## 2. Verificación automática

| Comando | Qué cubre |
|---------|-----------|
| `ruff check .` | Estilo (py312, línea 100) |
| `pytest` | Dominio (`leer_consulta`, `simular`, coherencia con `comparar_jugada` — SC-002), comparación sin corte por fecha (AC-2.15), lectura solo de lo publicado, API (`422`, páginas, mismo resultado con y sin sesión, sin escrituras), contratos exportados, catálogo `sim.*`, matriz de acceso (`/simulacion/` nivel P), estructura (`dominio/simulacion.py` sin Django), rendimiento (R-04) |
| `npm run lint -w frontend` · `npm run typecheck -w frontend` · `npm run test -w frontend` | Página y componentes de Next.js |
| `npm run e2e` | Guiones `006-hu01` a `006-hu05` contra Django; con `E2E_RUTAS_NEXT`, contra Next.js detrás de Caddy; axe, 360 px, sin scripts |
| `npm run lhci -- --base <enrutador> --ingreso <Django directo>` | Presupuesto de JavaScript de la página pública (R-24 de [003]) |

## 3. Escenarios manuales

Hacerlos en las dos interfaces (Django directo y Next.js detrás de Caddy), en claro y oscuro, a 1280 y a 360 px. Los números y concursos son los del escenario de `preparar_e2e`.

### A. Simular sin cuenta (HU-01)

1. Sin sesión, abrir la portada y elegir "Simulación" en la navegación. → Se ve el título, la bajada, la leyenda "Simulación sobre sorteos pasados…" y el formulario, sin resumen ni errores (AC-1.10). No se pide ingresar (AC-1.1).
2. Completar los seis números de la combinación con premios conocidos y pulsar "Simular". → Resumen con la combinación ordenada, el período del histórico completo, la cantidad de sorteos considerados y de premios en total y por modalidad; listado del más reciente al más antiguo (AC-1.1, AC-1.3, AC-4.3). Ningún total de importes (AC-1.4).
3. Pulsar el número de concurso de un renglón. → Abre el detalle público de ese sorteo (AC-1.2).
4. Simular la combinación sin premios. → Mensaje con la cantidad de sorteos considerados, sin aciertos ni "mejor coincidencia" (AC-1.5).
5. Ingresar como usuario, simular, abrir "Mis jugadas". → Ninguna jugada nueva (AC-1.7, SC-008). Volver a "Simulación" desde la navegación. → El formulario aparece vacío (AC-1.7). Ingresar como administrador y simular la misma combinación. → El mismo resultado (AC-1.8).
6. Cerrar la sesión y, con un cronómetro, ir desde la portada hasta el resultado de una combinación con premios: elegir "Simulación", completar los seis números y pulsar "Simular". → Menos de 1 minuto (SC-001).

### B. Reglas de premios en todo el histórico (HU-02)

Con las combinaciones preparadas del escenario, comprobar cada renglón contra el detalle público del sorteo (SC-002):

| Combinación del escenario | Se espera | Criterio |
|---------------------------|-----------|----------|
| 6 aciertos en el Primer Sorteo de 2015 | "Primer Premio" con su importe, no "Premio pendiente de determinación" | AC-2.1 |
| 5 aciertos en Revancha | Sin renglón de Revancha | AC-2.2 |
| 3 + 3 en Primer Sorteo y La Segunda | Ningún renglón de ese sorteo | AC-2.3 |
| Premio en dos modalidades del mismo sorteo | Dos renglones | AC-2.4 |
| Premio con importe sin publicar | "Información de premios pendiente de publicación" | AC-2.5 |
| Modalidad en Borrador | No aporta renglones | AC-2.6 |
| Modalidad "En revisión" | Renglón con "Información en revisión" | AC-2.7 |
| Premio Extra sin sus tres extracciones | Ningún renglón de Premio Extra | AC-2.8 |
| Seis números repartidos en el conjunto | Renglón de Premio Extra con 6 aciertos | AC-2.9 |
| 6 aciertos en Revancha con Premio Extra | Renglón de Revancha y ninguno de Premio Extra | AC-2.10 |
| Siempre Sale con categoría ganadora de 5 | "(5 aciertos)"; con ganadora de 6, sin renglón | AC-2.11 |
| Siempre Sale sin categoría ganadora | Sin renglón; línea "N resultados no se pudieron determinar…" en el resumen | AC-2.12, RN-13 |
| 6 aciertos con la categoría vacante | Sin renglón y sin contar en el resumen | AC-2.14, RN-12 |

Además, con un usuario que tenga una jugada de un sorteo anterior al 18/06/2024 (cargada antes de publicar sus números), el detalle de la jugada muestra el premio que corresponde y no "Premio pendiente de determinación" (AC-2.15).

### C. Errores (HU-03)

1. Dejar vacío "Número 3" → mensaje junto a ese campo, sin resultado (AC-3.1).
2. "07" en "Número 2" y "7" en "Número 5" → "El 07 ya está en la combinación" en "Número 5" (AC-3.2).
3. "50" o "ab" en un campo → rango permitido (AC-3.3).
4. "Fecha desde" posterior a "Fecha hasta" → mensaje en las fechas (AC-3.4).
5. Escribir en la dirección `?n1=03&n2=07&n3=11&n4=15&n5=28&n6=42&desde=2020-02-31` → fecha inexistente, con los valores conservados en los campos (AC-3.5, AC-3.6).
6. Con NVDA (o el lector disponible), enviar con errores → se anuncia el resumen de errores y cada campo dice su error (AC-3.7).

### D. Período (HU-04)

1. Fecha desde 01/01/2020 y hasta 31/12/2021 → solo premios de ese período; resumen "del 01/01/2020 al 31/12/2021" (AC-4.1).
2. Solo "Fecha desde"; luego solo "Fecha hasta" → períodos abiertos (AC-4.2).
3. Período sin sorteos → "0 sorteos considerados" y ningún listado (AC-4.4).
4. Un sorteo en el día exacto de un extremo → se considera (AC-4.5).

### E. Páginas y dirección (HU-05)

1. Combinación con más de 20 premios → "Premios 1 a 20 de N" y paginación; ir a la página 2 → la vista queda en "Premios" y se conservan números y período (AC-5.1, AC-5.5).
2. Recargar, volver con "Atrás", copiar la dirección en una ventana privada → mismo resultado (AC-5.2, AC-5.3, SC-005).
3. Cambiar `pagina=99` y `pagina=0` en la dirección → última y primera página, sin cambiar la dirección (AC-5.4).
4. Ingresar los números desordenados → mismo resultado y combinación ordenada en el resumen (AC-5.6).

### F. Sin scripts, 360 px y accesibilidad (NFR-001 a NFR-003, SC-007)

Repetir A.2, C.1 y E.1 con los scripts desactivados y a 360 px: todo funciona, sin desplazamiento horizontal; contraste AA en ambos temas; la sección "Simulación" de la navegación queda marcada como actual. Revisar capturas a 360 y 1280 px.

## 4. Medición (NFR-004, SC-003)

Con el entorno paritario (`docker compose up -d db`, PostgreSQL 16) y el histórico completo cargado (~1.300 sorteos, [004]) o el conjunto sintético de la prueba de rendimiento:

1. Simular 20 combinaciones distintas sin período y medir el tiempo de respuesta de `/simulacion/` (registro del servidor o herramientas del navegador).
2. Se espera que al menos 19 de 20 respondan en menos de 2 s. Registrar los tiempos en `verificacion-final.md`.
3. Si no se cumple, aplicar las medidas de [research R-04](research.md) en su orden.
4. Contar los sorteos con Siempre Sale publicado sin categoría ganadora publicada. Si superan 10, informar al responsable para revisar D-01 antes de la entrega (spec, Supuestos; RN-13).

**Observación de operación**: la operación no tiene un límite propio de consultas; cada consulta cuesta lo mismo sin importar la combinación (R-04).
