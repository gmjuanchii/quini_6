# Especificación funcional (Feature Specification): Simulación de una combinación contra el histórico

**Feature Branch**: `006-simulacion-historico`

**Created**: 13/12/2026

**Status**: **Aprobada (13/12/2026)** por el responsable del proyecto, después de resolver los hallazgos de `/speckit-analyze` (Clarifications, sesión `/speckit-analyze`). Incorpora las decisiones previas (sesión previa a `/speckit-specify`), las tres preguntas de `/speckit-specify` (D-01 a D-03) y la de `/speckit-clarify`, todas del 13/12/2026. No quedan decisiones abiertas.

**Input**: [Preespecificación del responsable del proyecto](../../docs/preespecificacion-006-simulacion.md) del 13/12/2026: "Cualquier persona, con o sin cuenta, ingresa seis números y la aplicación le informa en qué sorteos del histórico publicado esa combinación habría obtenido premio: número y fecha del sorteo, modalidad, categoría y cuánto habría ganado en esa fecha (importe individual publicado)". Sus reglas propuestas RS-01 a RS-10 se numeran aquí como RN-01 a RN-10.

**Marco normativo**: [Constitución del proyecto QUINI_6 v1.4.0](../../.specify/memory/constitution.md), citada como "Const. N". Se apoya en las especificaciones aprobadas [001](../001-quini6-mvp/spec.md), [002](../002-extraccion-historica-csv/spec.md), [003](../003-modernizacion-ui-ux/spec.md), [004](../004-administracion-carga-csv/spec.md) y [005](../005-sistema-diseno-patrones/spec.md), y modifica la regla [001] RN-33 (ver "Relación con las especificaciones anteriores").

**Convención de identificadores**: los IDs de este documento (HU-, AC-, FR-, NFR-, RN-, SC-, D-) son locales a la spec 006. Desde otra spec o desde el código se citan con el prefijo `[006]`. Las referencias a specs anteriores llevan su prefijo, por ejemplo `[001] RN-52`. "Las dos interfaces" son la actual y la nueva de [003] (HU-14), que conviven hasta la conmutación.

---

## Contexto y alcance

### Objetivo

Permitir que cualquier persona compruebe, sobre los sorteos ya publicados, en cuáles una combinación de seis números habría obtenido premio, en qué modalidad y categoría, y cuál fue el importe individual publicado en esa fecha. Es una consulta **informativa y descriptiva** sobre sorteos pasados: no es una apuesta, no registra una jugada, no predice resultados y no recomienda números (Const. III, V y VIII; [001] RN-47).

### Incluido

- Nueva sección pública "Simulación" en la navegación principal.
- Ingreso de una combinación de seis números y, opcionalmente, de un período ("Fecha desde", "Fecha hasta").
- Evaluación de la combinación en cada sorteo y modalidad publicados, con las mismas reglas que la comparación de una jugada registrada ([001] US5).
- Resumen de la simulación y listado de los premios, en páginas de 20.
- Dirección compartible: la combinación, el período y la página quedan en la dirección.
- Las dos interfaces, con el mismo marcado, rol y nombre accesible.
- Modificación de [001] RN-33: las reglas de premios rigen para todo el histórico cargado.

### Fuera del alcance

- Sumar importes o mostrar un total ganado.
- Mostrar aciertos sin premio o "la mejor coincidencia".
- Simular desde una jugada del historial de un usuario registrado.
- Guardar simulaciones, llevar un historial de simulaciones o guardar "combinaciones favoritas".
- Convertir una simulación en una jugada registrada.
- Generar números al azar, sugerir combinaciones o calificar números ("calientes", "fríos").
- Ajustar importes por inflación o expresarlos en moneda de otra fecha.
- Calcular o estimar importes no publicados ([001] RN-27).
- Simular contra sorteos o modalidades sin publicar.
- Simular varias combinaciones a la vez o combinaciones de más de seis números (jugadas múltiples).

### Actores y permisos

| Actor | Puede simular | Diferencias |
|-------|---------------|-------------|
| Visitante (sin cuenta) | Sí, sin iniciar sesión | Ninguna |
| Usuario registrado | Sí | Ninguna: la simulación no se guarda ni se asocia a su cuenta |
| Administrador | Sí | Ninguna: ve lo mismo que el público (solo información publicada) |

## Clarifications

### Session 2026-12-13 (decisiones del responsable del proyecto, antes de `/speckit-specify`)

- Q: ¿Qué pasa con los sorteos anteriores al 18/06/2024 ([001] RN-33)? → A: Los datos van desde 2014 (y antes si es posible). Se modifica RN-33: las reglas actuales de premios valen para todo el histórico cargado (RN-11).
- Q: ¿Se muestra un total ganado? → A: No. Se informa cada sorteo y cuánto habría ganado en su fecha (RN-04).
- Q: ¿Se muestran los aciertos sin premio? → A: No, tampoco la mejor coincidencia. Solo los sorteos y modalidades con premio (RN-03).
- Q: ¿Se puede acotar el período? → A: Sí, con "Fecha desde" y "Fecha hasta", opcionales. Por defecto, todo el histórico (RN-07).
- Q: ¿Dónde se ubica y cómo se llama? → A: Nueva entrada "Simulación" en la navegación principal (FR-001).
- Q: ¿En qué interfaces? → A: Django y Next.js (NFR-002).
- Q: ¿La dirección se puede compartir? → A: Sí, con un formulario que se envía por la dirección y funciona sin scripts (RN-08).
- Q: ¿Se puede simular desde una jugada propia? → A: No, queda fuera del alcance de esta versión.
- Q: ¿Cuántos premios por página? → A: 20, como el listado público de [005] (D-01 de [005]).

### Session 2026-12-13 (`/speckit-specify`)

- Q (D-01): ¿El resumen informa cuántos resultados quedaron como "Premio pendiente de determinación"? → A: Sí, una línea en el resumen con la cantidad, sin detalle de cuáles (RN-13, AC-2.12).
- Q (D-02): ¿Qué muestra un premio cuya categoría quedó vacante en ese sorteo? → A: No se muestra. Solo se listan premios con importe individual publicado mayor que cero; un renglón con la categoría vacante o con importe $ 0,00 se oculta (RN-12, AC-2.14).
- Q (D-02, seguimiento): ¿Y los premios con el importe individual todavía sin publicar? → A: Se muestran con "Información de premios pendiente de publicación", como dice la preespecificación ([001] RN-27, AC-2.5).
- Q (D-03): ¿Cómo se compone el formulario? → A: Un único formulario con la combinación y el período, y un único botón principal "Simular" (FR-002).

### Session 2026-12-13 (`/speckit-clarify`)

- Q: ¿Cómo se ingresan los seis números de la combinación? → A: Con seis campos numéricos, "Número 1" a "Número 6", no con la grilla de "Registrar jugada". Es un componente nuevo: el plan lo propone como patrón y espera su aprobación (FR-002, NFR-006).

### Session 2026-12-13 (`/speckit-analyze`)

- C1: la spec pasa a "Aprobada" y la Fase 1 de `tasks.md` agrega la puerta T000 (Const. I).
- I1: AC-2.12 se corrige según [001] RN-52 d (en Siempre Sale, cualquier cantidad de aciertos menor que 6 sin categoría ganadora publicada queda pendiente); D-01 no cambia. Supuesto nuevo con los datos cargados al 13/12/2026.
- I2: los parámetros de más en la dirección (por ejemplo, `n7`) se ignoran, como cualquier parámetro desconocido.
- I3: los errores de la combinación se muestran debajo de los seis campos, con el nombre de cada campo; los de las fechas, junto a cada una (FR-003, AC-3.1 a AC-3.3; `contracts/patrones.md` § 2).
- I4: se aprueba una excepción a la convención de `CLAUDE.md` "validación previa con los mismos textos del servidor": no aplica a consultas `GET` sin efectos como la simulación (plan, research R-10).

## Escenarios de usuario y pruebas (User Scenarios & Testing) *(obligatorio)*

Los números, concursos e importes de los escenarios son ilustrativos.

### Historia de usuario 1 (HU-01) — Simular una combinación y ver en qué sorteos habría ganado (Prioridad: P1)

Como cualquier persona, con o sin cuenta, quiero ingresar seis números y ver en qué sorteos publicados esa combinación habría obtenido premio, con la modalidad, la categoría y el importe que se pagó en esa fecha, para conocer el historial de esos números sin registrarme.

**Por qué esta prioridad**: es el propósito de la funcionalidad; sin esta historia no hay nada que entregar.

**Prueba independiente**: con sorteos publicados en la aplicación, una persona sin sesión elige "Simulación" en la navegación, ingresa una combinación que tuvo premios conocidos y otra que nunca los tuvo, y comprueba el resumen, el listado y el mensaje de ausencia de premios.

**Escenarios de aceptación**:

1. **AC-1.1** — **Dado** un visitante sin sesión, **cuando** elige "Simulación" en la navegación principal, ingresa seis números válidos y confirma, **entonces** ve el resumen con el período considerado, la cantidad de sorteos considerados y la cantidad de premios obtenidos (en total y por modalidad), y el listado de premios, sin que se le pida iniciar sesión (Const. III).
2. **AC-1.2** — **Dado** una combinación que en el concurso N.º 3200 tuvo 6 aciertos en Revancha, con importe individual publicado, **cuando** se simula, **entonces** el listado muestra un renglón con "N.º 3200", su fecha dd/mm/aaaa, "Revancha", "6 aciertos", "Premio Revancha" y el importe con formato "$ 1.234,56", y el número de concurso lleva al detalle público de ese sorteo.
3. **AC-1.3** — **Dado** una combinación con premios en varios sorteos, **cuando** se muestra el listado, **entonces** los renglones van del sorteo más reciente al más antiguo y, dentro de un mismo sorteo, en el orden Primer Sorteo, La Segunda, Revancha, Siempre Sale y Premio Extra.
4. **AC-1.4** — **Dado** cualquier simulación con premios, **cuando** se muestra el resultado, **entonces** no aparece ningún total ni suma de importes (RN-04).
5. **AC-1.5** — **Dado** una combinación que nunca obtuvo premio en el período, **cuando** se simula, **entonces** ve un mensaje que lo indica junto con la cantidad de sorteos considerados, sin aciertos ni "mejor coincidencia" (RN-03).
6. **AC-1.6** — **Dado** cualquier simulación, **cuando** se muestran los resultados, **entonces** se acompañan de la leyenda "Simulación sobre sorteos pasados. No predice resultados futuros." y no aparece ninguna sugerencia, predicción ni calificación de números (RN-10).
7. **AC-1.7** — **Dado** un usuario registrado, **cuando** simula y luego revisa "Mis jugadas", **entonces** no aparece ninguna jugada nueva, y al volver a "Simulación" el formulario no recuerda la combinación anterior salvo que esté en la dirección (RN-09).
8. **AC-1.8** — **Dado** un administrador con sesión, **cuando** simula, **entonces** ve exactamente el mismo resultado que un visitante para la misma combinación y el mismo período (RN-01).
9. **AC-1.9** — **Dado** que no hay ningún sorteo publicado en la aplicación, **cuando** se simula, **entonces** se ve el mensaje de ausencia de información con "0 sorteos considerados" y ningún listado.
10. **AC-1.10** — **Dado** que se abre "Simulación" sin combinación, **cuando** se carga la página, **entonces** se ve solo el formulario y la leyenda, sin resumen ni listado ni mensajes de error.

---

### Historia de usuario 2 (HU-02) — Premios determinados con las reglas de una jugada, en todo el histórico (Prioridad: P1)

Como cualquier persona, quiero que cada sorteo se evalúe exactamente como se evaluaría una jugada registrada, también en los sorteos anteriores a 2024, para confiar en que lo que veo es lo que habría correspondido según la información publicada.

**Por qué esta prioridad**: la exactitud tiene prioridad sobre la presentación (Const. VIII). Sin la modificación de [001] RN-33, todos los sorteos anteriores al 18/06/2024 quedarían como "Premio pendiente de determinación" y la simulación no informaría casi nada del histórico.

**Prueba independiente**: con sorteos de prueba de 2015 y de 2025 cuyos resultados y premios se conocen, se simulan combinaciones preparadas para cada regla de premios por modalidad y se comparan los renglones con lo que muestra la comparación de una jugada con los mismos números.

**Escenarios de aceptación**:

1. **AC-2.1** — **Dado** un sorteo de 2015 en el que la combinación tiene 6 aciertos en el Primer Sorteo, **cuando** se simula, **entonces** ese sorteo figura con "Primer Premio" y su importe individual publicado, no como "Premio pendiente de determinación" (RN-11).
2. **AC-2.2** — **Dado** una combinación con 5 aciertos en Revancha en algún sorteo, **cuando** se simula, **entonces** ese sorteo no figura en el listado por Revancha ([001] RN-51).
3. **AC-2.3** — **Dado** una combinación con 3 aciertos en el Primer Sorteo y otros 3 en La Segunda del mismo sorteo, **cuando** se simula, **entonces** ese sorteo no figura en el listado por ninguna de las dos: los aciertos no se suman entre extracciones ([001] RN-28, RN-50).
4. **AC-2.4** — **Dado** una combinación con premio en dos modalidades del mismo sorteo (por ejemplo, Tercer Premio del Primer Sorteo y Segundo Premio de La Segunda), **cuando** se simula, **entonces** el listado muestra un renglón por cada modalidad ([001] RN-54).
5. **AC-2.5** — **Dado** un premio de una categoría no vacante cuyo importe individual no está publicado (porque la información de premios no se publicó o se publicó sin ese importe), **cuando** se simula, **entonces** el renglón muestra "Información de premios pendiente de publicación" y ningún importe estimado ([001] RN-27).
6. **AC-2.6** — **Dado** un sorteo con alguna modalidad en Borrador u Observado, **cuando** se simula, **entonces** esa modalidad no aporta resultados, aunque la combinación hubiera tenido premio con esos números (RN-01).
7. **AC-2.7** — **Dado** una modalidad publicada con el aviso "Información en revisión", **cuando** la combinación obtiene premio en ella, **entonces** el renglón se muestra con sus valores publicados y el aviso "Información en revisión" (RN-05).
8. **AC-2.8** — **Dado** un sorteo con Premio Extra en el que alguna de las tres extracciones (Primer Sorteo, La Segunda o Revancha) no está publicada, **cuando** se simula, **entonces** el Premio Extra de ese sorteo no aporta resultados y no se informa ningún resultado parcial (RN-06).
9. **AC-2.9** — **Dado** una combinación cuyos seis números están en el conjunto del Premio Extra de un sorteo, repartidos entre extracciones, sin 6 aciertos en ninguna extracción y con la categoría ganadora publicada de 6 (o sin publicar), **cuando** se simula, **entonces** el listado muestra "Premio Extra", "6 aciertos" y "Premio Extra (6 aciertos)" ([001] RN-31 a).
10. **AC-2.10** — **Dado** una combinación con 6 aciertos en el Primer Sorteo, en La Segunda o en Revancha de un sorteo con Premio Extra, **cuando** se simula, **entonces** el listado muestra ese premio y ningún renglón de Premio Extra para ese sorteo ([001] RN-53).
11. **AC-2.11** — **Dado** una combinación con 5 aciertos en Siempre Sale y una categoría ganadora publicada de 5 aciertos, **cuando** se simula, **entonces** el listado muestra "Siempre Sale", "5 aciertos" y "Siempre Sale (5 aciertos)"; **dado** que la categoría ganadora publicada es de 6, ese sorteo no figura por Siempre Sale ([001] RN-52 b y c).
12. **AC-2.12** — **Dado** un sorteo cuya categoría ganadora de Siempre Sale no está publicada y en el que la combinación tiene menos de 6 aciertos en Siempre Sale (cualquier cantidad, de 0 a 5; [001] RN-52 d), o cuya categoría ganadora de Premio Extra no está publicada y la combinación tiene 4 o 5 aciertos en el conjunto ([001] RN-31 d), o en el que la combinación tiene más aciertos que la categoría ganadora publicada ([001] RN-52 e, RN-31 e), **cuando** se simula, **entonces** ese sorteo no figura en el listado por esa modalidad, porque su resultado es "Premio pendiente de determinación" ([001] RN-52 d y e, RN-31 d y e), y el resumen agrega una línea con la cantidad de resultados que no se pudieron determinar por falta de información publicada, sin decir cuáles (RN-13). Si no hay ninguno, la línea no aparece.
13. **AC-2.13** — **Dado** un sorteo en el que una modalidad no era aplicable (por ejemplo, un sorteo sin Siempre Sale o sin Premio Extra), **cuando** se simula, **entonces** esa modalidad no se evalúa ni aparece como pendiente ([001] RN-13).
14. **AC-2.14** — **Dado** una combinación con 6 aciertos en una categoría que en ese sorteo quedó vacante (sin ganadores reales), **cuando** se simula, **entonces** ese premio no figura en el listado ni se cuenta en el resumen; lo mismo ocurre con cualquier premio cuyo importe individual publicado sea $ 0,00. Nunca se calcula ni se estima un importe ([001] RN-27; RN-12).
15. **AC-2.15** — **Dado** un usuario registrado con una jugada de un sorteo anterior al 18/06/2024 con números publicados, **cuando** consulta su comparación, **entonces** ve el resultado de premio que surge de [001] RN-49 a RN-54 y no "Premio pendiente de determinación" por la fecha (RN-11; reemplaza [001] AC-5.11).

---

### Historia de usuario 3 (HU-03) — Saber qué corregir cuando la combinación no es válida (Prioridad: P2)

Como cualquier persona, quiero que la aplicación me diga qué corregir si la combinación o el período no son válidos, para poder simular sin adivinar el error.

**Por qué esta prioridad**: sin validación no se puede simular con confianza, pero la historia se apoya en HU-01.

**Prueba independiente**: se intenta simular con cinco números, con un número repetido, con un número fuera de 00 a 45, con un texto en lugar de un número y con "Fecha desde" posterior a "Fecha hasta", desde el formulario y escribiendo la dirección a mano.

**Escenarios de aceptación**:

1. **AC-3.1** — **Dado** que se deja vacío alguno de los seis campos "Número 1" a "Número 6", **cuando** se intenta simular, **entonces** ve, debajo de la combinación y con el nombre de cada campo vacío, que falta completarlo (por ejemplo, "Falta el número 3"), y no se muestra ningún resultado ([001] RN-02).
2. **AC-3.2** — **Dado** que dos campos tienen el mismo número (por ejemplo, 07 en "Número 2" y "7" en "Número 5"), **cuando** se intenta simular, **entonces** ve, debajo de la combinación y en la línea del segundo campo repetido, el mensaje "Número 5: El 07 ya está en la combinación" (redacción final en el catálogo, adaptada de [001] AC-4.5) y no se muestra ningún resultado ([001] RN-03).
3. **AC-3.3** — **Dado** que en un campo se ingresa un valor fuera del rango 00 a 45 o que no es un número entero, **cuando** se intenta simular, **entonces** ve el rango permitido debajo de la combinación, con el nombre de ese campo, y no se muestra ningún resultado ([001] RN-01).
4. **AC-3.4** — **Dado** que "Fecha desde" es posterior a "Fecha hasta", **cuando** se intenta simular, **entonces** ve qué debe corregir junto a esas fechas y no se muestra ningún resultado (RN-07).
5. **AC-3.5** — **Dado** que una fecha no es válida (por ejemplo, 31/02/2020), **cuando** se intenta simular, **entonces** ve qué debe corregir y no se muestra ningún resultado.
6. **AC-3.6** — **Dado** una dirección escrita a mano o recortada con cualquiera de los errores de AC-3.1 a AC-3.5, **cuando** se abre, **entonces** ve los mismos mensajes que con el formulario, los valores ingresados se conservan en los campos para corregirlos, y no se muestra ningún resultado (RN-08).
7. **AC-3.7** — **Dado** un error en el formulario, **cuando** se muestra, **entonces** el foco o el anuncio de errores permite a un lector de pantalla saber qué campos corregir, y los mensajes son los mismos con y sin scripts.

---

### Historia de usuario 4 (HU-04) — Acotar la simulación a un período (Prioridad: P2)

Como cualquier persona, quiero limitar la simulación a un período de fechas, para saber cómo le habría ido a la combinación en los años que me interesan.

**Por qué esta prioridad**: amplía el valor de HU-01, que ya funciona con todo el histórico.

**Prueba independiente**: con sorteos publicados entre 2019 y 2022, se simula la misma combinación con todo el histórico, con solo "Fecha desde", con solo "Fecha hasta" y con ambas, y se comparan los resúmenes y los listados.

**Escenarios de aceptación**:

1. **AC-4.1** — **Dado** que se elige "Fecha desde" 01/01/2020 y "Fecha hasta" 31/12/2021, **cuando** se simula, **entonces** solo figuran premios de sorteos con fecha en ese período, ambos extremos incluidos, y el resumen muestra "del 01/01/2020 al 31/12/2021" y la cantidad de sorteos considerados de ese período (RN-07).
2. **AC-4.2** — **Dado** que se completa solo "Fecha desde", **cuando** se simula, **entonces** se consideran los sorteos desde esa fecha hasta el más reciente publicado; **dado** que se completa solo "Fecha hasta", se consideran desde el más antiguo publicado hasta esa fecha.
3. **AC-4.3** — **Dado** que no se elige ningún período, **cuando** se simula, **entonces** el resumen muestra el período del histórico completo con la fecha del sorteo más antiguo y la del más reciente considerados.
4. **AC-4.4** — **Dado** un período sin sorteos publicados, **cuando** se simula, **entonces** ve el mensaje de ausencia de información con "0 sorteos considerados" y ningún listado.
5. **AC-4.5** — **Dado** un sorteo con la fecha exactamente igual a "Fecha desde" o a "Fecha hasta", **cuando** se simula, **entonces** ese sorteo se considera.

---

### Historia de usuario 5 (HU-05) — Recorrer los premios por páginas y compartir la simulación (Prioridad: P2)

Como cualquier persona, quiero recorrer los premios por páginas y poder recargar o compartir la dirección de la simulación, para consultar combinaciones con muchos premios en el teléfono y mostrárselas a otra persona.

**Por qué esta prioridad**: las combinaciones con muchos premios (por ejemplo, Tercer Premio frecuente) generan listados largos; compartir la dirección es una decisión del responsable.

**Prueba independiente**: con una combinación que tiene más de 20 premios, se recorre la página 2, se recarga, se vuelve con "Atrás", se copia la dirección en otra ventana sin sesión y se abre una dirección con una página mayor que la última.

**Escenarios de aceptación**:

1. **AC-5.1** — **Dado** una simulación con más de 20 premios, **cuando** se muestra el listado, **entonces** aparecen 20 por página, con el total ("Premios 1 a 20 de 47") y la paginación común de [005] RN-10, y al cambiar de página se conservan los números y el período.
2. **AC-5.2** — **Dado** el resultado de una simulación en cualquier página, **cuando** se copia la dirección y se abre en otra ventana, con o sin sesión, **entonces** se ve el mismo resultado (RN-08).
3. **AC-5.3** — **Dado** una página del listado, **cuando** se recarga o se vuelve con "Atrás", **entonces** se ve la misma página.
4. **AC-5.4** — **Dado** una dirección con una página mayor que la última, **cuando** se abre, **entonces** se ve la última página disponible; con una página inválida (texto o cero), se ve la primera. En ambos casos, sin redirigir, igual en las dos interfaces (como [005] AC-10.3).
5. **AC-5.5** — **Dado** un enlace de página, **cuando** se sigue, **entonces** la vista queda en el título del listado de premios, con y sin scripts (como [005] AC-10.1).
6. **AC-5.6** — **Dado** una combinación ingresada en los seis campos en cualquier orden (por ejemplo, 42, 7, 15, 03, 28 y 11), **cuando** se simula, **entonces** el resultado es el mismo que con los números ordenados; el resumen muestra la combinación ordenada de menor a mayor con dos dígitos ("03 07 11 15 28 42"), y los campos conservan el orden en que se ingresaron.

---

### Casos límite (Edge Cases)

| Tema | Caso | Referencia |
|------|------|------------|
| Combinación | Algún campo vacío | AC-3.1, [001] RN-02 |
| Combinación | Parámetros de más en la dirección (por ejemplo, `n7`) | RN-08: se ignoran, como cualquier parámetro desconocido; la combinación son los seis campos del formulario |
| Combinación | Número repetido | AC-3.2, [001] RN-03 |
| Combinación | Número fuera de 00 a 45, texto, decimal o vacío | AC-3.3, [001] RN-01 |
| Combinación | Números con o sin cero inicial ("7" y "07") | AC-5.6 |
| Combinación | Números en distinto orden | AC-5.6 |
| Período | "Fecha desde" posterior a "Fecha hasta" | AC-3.4, RN-07 |
| Período | Fecha inexistente o con formato inválido | AC-3.5 |
| Período | Período sin sorteos publicados | AC-4.4 |
| Período | Sorteo en el día exacto de un extremo | AC-4.5 |
| Dirección | Parámetros inválidos, faltantes o repetidos en la dirección | AC-3.6, RN-08 |
| Dirección | Página mayor que la última, cero o texto | AC-5.4 |
| Universo | Ningún sorteo publicado | AC-1.9 |
| Universo | Modalidad en Borrador u Observado | AC-2.6, RN-01 |
| Universo | Modalidad no aplicable en el sorteo | AC-2.13, [001] RN-13 |
| Universo | Sorteo con solo algunas modalidades publicadas | FR-004: se evalúan las publicadas; el sorteo cuenta como considerado |
| Universo | Premio Extra con alguna extracción sin publicar | AC-2.8, RN-06 |
| Reglas | Sorteo anterior al 18/06/2024 | AC-2.1, RN-11 |
| Reglas | Aciertos sumados entre extracciones por error | AC-2.3, [001] RN-28 |
| Reglas | 4 o 5 aciertos en Revancha | AC-2.2, [001] RN-51 |
| Reglas | Siempre Sale o Premio Extra sin categoría ganadora publicada | AC-2.12, RN-13 |
| Reglas | Aciertos mayores que la categoría ganadora publicada | AC-2.12, RN-13 |
| Reglas | Exclusión del Premio Extra por 6 aciertos en una extracción | AC-2.10, [001] RN-53 |
| Reglas | Premio en varias modalidades del mismo sorteo | AC-2.4, [001] RN-54 |
| Importes | Importe individual no publicado | AC-2.5, [001] RN-27 |
| Importes | Categoría vacante en ese sorteo o importe individual $ 0,00 | AC-2.14, RN-12 |
| Importes | Categoría con ganadores pero ganadores "no disponible" y sin importe publicado | AC-2.5: se muestra con el texto pendiente (no consta que sea vacante) |
| Importes | Modalidad "En revisión" | AC-2.7, RN-05 |
| Importes | Corrección publicada después de una simulación compartida | FR-011: la dirección muestra siempre la información publicada vigente |
| Privacidad | Usuario registrado que simula | AC-1.7, RN-09 |

## Requisitos (Requirements) *(obligatorio)*

### Requisitos funcionales (Functional Requirements)

**Acceso y formulario**

- **FR-001**: El sistema DEBE ofrecer la entrada "Simulación" en la navegación principal, visible para visitantes, usuarios registrados y administradores, sin pedir iniciar sesión. *(HU-01; Const. III)*
- **FR-002**: El sistema DEBE permitir ingresar una combinación de seis números entre 00 y 45, distintos entre sí, y, opcionalmente, "Fecha desde" y "Fecha hasta" (fecha del sorteo), en un único formulario con un único botón principal, "Simular", que envía juntos la combinación y el período y que no se envía solo al cambiar un campo (D-03). La combinación se ingresa en seis campos numéricos, "Número 1" a "Número 6", que aceptan los números con o sin cero inicial; al volver a mostrar el formulario, cada campo conserva el valor ingresado. *(HU-01, HU-04)*
- **FR-003**: El sistema DEBE validar la combinación y el período con las reglas de [001] RN-01 a RN-03 y RN-07 de esta spec, mostrar qué corregir en cada campo con error (en la combinación, debajo de los seis campos y con el nombre del campo; en las fechas, junto a cada una), con textos del catálogo común, conservar los valores ingresados y no mostrar ningún resultado mientras haya un error. *(HU-03)*

**Evaluación**

- **FR-004**: El sistema DEBE considerar los sorteos del período elegido que tengan al menos una modalidad con números publicados (incluidas las "En revisión"), y evaluar la combinación en cada modalidad aplicable y publicada de esos sorteos. *(HU-01, HU-02; RN-01)*
- **FR-005**: El sistema DEBE evaluar cada sorteo y modalidad con las mismas reglas que la comparación de una jugada registrada ([001] RN-28, RN-31, RN-49 a RN-54), para todos los sorteos sin límite de fecha (RN-11), de modo que una misma combinación produzca el mismo resultado de premio que una jugada con esos números. *(HU-02; RN-02)*
- **FR-006**: El sistema DEBE evaluar el Premio Extra de un sorteo solo si sus tres extracciones están publicadas. *(HU-02; RN-06)*

**Resultado**

- **FR-007**: El sistema DEBE mostrar un resumen con el período considerado (el elegido o el del histórico completo, con sus fechas), la cantidad de sorteos considerados y la cantidad de premios obtenidos, en total y por modalidad, sin sumar importes; y, si los hay, la cantidad de resultados que quedaron como "Premio pendiente de determinación". *(HU-01, HU-02, HU-04; RN-04, RN-13)*
- **FR-008**: El sistema DEBE mostrar un listado con un renglón por cada sorteo y modalidad con resultado "Con premio", salvo los de una categoría vacante o con importe individual publicado $ 0,00, con: número de concurso (enlace al detalle público del sorteo), fecha del sorteo, modalidad, aciertos, categoría e importe individual publicado o "Información de premios pendiente de publicación". *(HU-01, HU-02; RN-03, RN-12, [001] RN-27)*
- **FR-009**: El sistema DEBE ordenar el listado del sorteo más reciente al más antiguo y, dentro de un sorteo, por modalidad (Primer Sorteo, La Segunda, Revancha, Siempre Sale, Premio Extra), y paginarlo de a 20 con la paginación común de [005]. *(HU-01, HU-05)*
- **FR-010**: El sistema DEBE mostrar, cuando la combinación no obtuvo ningún premio en el período, un mensaje que lo diga con la cantidad de sorteos considerados; y, cuando no hay sorteos considerados, el mensaje de ausencia de información. *(HU-01, HU-04)*
- **FR-011**: El sistema DEBE calcular la simulación en cada consulta con la información publicada vigente, sin guardarla ni asociarla a ninguna cuenta. *(HU-01, HU-05; RN-09)*
- **FR-012**: El sistema DEBE acompañar todo resultado con la leyenda "Simulación sobre sorteos pasados. No predice resultados futuros." (redacción final en el catálogo) y no mostrar sugerencias, predicciones ni calificaciones de números. *(HU-01; RN-10)*
- **FR-013**: El sistema DEBE mostrar el aviso "Información en revisión" en los renglones de modalidades publicadas que están "En revisión". *(HU-02; RN-05)*

**Dirección**

- **FR-014**: El sistema DEBE enviar el formulario por la dirección, de modo que la combinación, el período y la página queden en ella, y que abrir esa dirección reproduzca la misma simulación con la información publicada vigente. *(HU-05; RN-08)*

**Modificación de [001]**

- **FR-015**: La comparación de jugadas registradas DEBE aplicar [001] RN-31 y RN-49 a RN-54 a todos los sorteos cargados, sin límite de fecha, en las modalidades que cada sorteo tiene como aplicables. *(HU-02; RN-11)*

### Requisitos de calidad (no funcionales)

- **NFR-001**: Toda la pantalla, incluidos el formulario, los errores, el resumen, el listado y la paginación, funciona sin scripts ([003] NFR-007).
- **NFR-002**: La pantalla existe en las dos interfaces con el mismo marcado, rol y nombre accesible en cada componente, de modo que un mismo recorrido automatizado sirva para ambas.
- **NFR-003**: Desde 360 px de ancho no hay desplazamiento horizontal; contraste AA en los temas claro y oscuro; sin incidencias de accesibilidad críticas ni graves.
- **NFR-004**: Con todo el histórico cargado (desde 2014, alrededor de 1.300 sorteos), el 95 % de las simulaciones muestran su resultado en menos de 2 segundos (la misma medida que SC-003).
- **NFR-005**: Formatos es-AR: números con dos dígitos, importes "$ 1.234,56" y fechas dd/mm/aaaa (Const. VII). Todos los textos visibles salen del catálogo común.
- **NFR-006**: La composición sigue los patrones aprobados de [005] (`ui/patrones.md`); si la pantalla necesita una composición propia, se propone en el plan y se aprueba antes de implementarla.

### Reglas de negocio

| ID | Regla | Estado | Historias |
|----|-------|--------|-----------|
| RN-01 | La simulación usa solo información publicada, la misma que ve el público en la consulta de resultados. Nunca usa información en Borrador u Observado ni información que el público no puede ver. | Aprobada (13/12/2026) | HU-01, HU-02 |
| RN-02 | Cada sorteo y modalidad se evalúa con las mismas reglas y los mismos textos de resultado que la comparación de una jugada registrada ([001] RN-28 a RN-32, RN-49 a RN-54 y RN-33 modificada por RN-11). Si esas reglas cambian, la simulación cambia con ellas. El aviso "Actualizado por corrección del resultado oficial" de [001] RN-32 no se aplica, porque la simulación no tiene una comparación anterior. | Aprobada (13/12/2026) | HU-02 |
| RN-03 | El listado incluye solo los resultados "Con premio". No informa aciertos sin premio ni la mejor coincidencia. | Aprobada (13/12/2026) | HU-01 |
| RN-04 | No se suman importes. Cada premio muestra el importe individual publicado para ese sorteo, en pesos de su fecha. | Aprobada (13/12/2026) | HU-01 |
| RN-05 | Una modalidad publicada con el aviso "Información en revisión" se incluye con sus valores publicados y ese aviso ([001] RN-24, RN-29). | Aprobada (13/12/2026) | HU-02 |
| RN-06 | El Premio Extra de un sorteo solo se evalúa si sus tres extracciones están publicadas ([001] AC-5.29). Si falta alguna, ese Premio Extra no se considera y no se informa ningún resultado parcial. | Aprobada (13/12/2026) | HU-02 |
| RN-07 | Por defecto, el período es todo el histórico publicado. "Fecha desde" y "Fecha hasta" son opcionales, se pueden usar por separado o juntas e incluyen ambos extremos. Si "Fecha desde" es posterior a "Fecha hasta", se informa el error y no se muestra ningún resultado. | Aprobada (13/12/2026) | HU-03, HU-04 |
| RN-08 | La combinación, el período y la página van en la dirección. Valores inválidos de la combinación o del período en la dirección producen los mismos mensajes que el formulario; una página inválida o fuera de rango se trata como en [005] AC-10.3. | Aprobada (13/12/2026) | HU-03, HU-05 |
| RN-09 | La simulación no se guarda ni queda asociada a ninguna cuenta. | Aprobada (13/12/2026) | HU-01 |
| RN-10 | No se muestra ninguna sugerencia, predicción ni calificación de números ([001] RN-47). | Aprobada (13/12/2026) | HU-01 |
| RN-11 | **Modifica [001] RN-33.** Las reglas [001] RN-31 y RN-49 a RN-54 rigen para todos los sorteos cargados, sin límite de fecha, tanto en la simulación como en la comparación de jugadas registradas. Cada sorteo se evalúa solo en las modalidades que tiene cargadas como aplicables ([001] RN-13), así que una modalidad que no existía en un sorteo no se evalúa. El responsable del proyecto declara que esas categorías corresponden a todo el histórico. | Aprobada (13/12/2026) | HU-02 |
| RN-12 | El listado muestra solo premios que se pagaron: un resultado "Con premio" en una categoría que en ese sorteo quedó vacante (cero ganadores publicados) o cuyo importe individual publicado es $ 0,00 no se muestra ni se cuenta en el resumen. Un premio de una categoría no vacante con el importe individual todavía sin publicar sí se muestra, con "Información de premios pendiente de publicación" ([001] RN-27). | Aprobada (13/12/2026, D-02) | HU-01, HU-02 |
| RN-13 | El resumen informa, en una línea y sin detallar cuáles, la cantidad de resultados de sorteo y modalidad que quedaron como "Premio pendiente de determinación" ([001] RN-31 d y e, RN-52 d y e). La línea no aparece si la cantidad es cero (Const. VIII: la información incompleta se comunica). | Aprobada (13/12/2026, D-01) | HU-01, HU-02 |

### Entidades clave (Key Entities)

Ninguna entidad nueva se guarda: todo es derivado y se calcula en cada consulta.

- **Combinación simulada** (derivada): seis números distintos entre 00 y 45, más el período opcional ("Fecha desde", "Fecha hasta") y la página. Vive solo en la dirección.
- **Resultado de simulación por sorteo y modalidad** (derivado): concurso, fecha del sorteo, modalidad, aciertos, resultado de premio con su categoría, importe individual publicado o su ausencia, y aviso de revisión. Equivale a los datos 2, 4 y 5 de [001] RN-29 para una jugada con esos números.
- **Resumen de simulación** (derivado): período considerado, cantidad de sorteos considerados, cantidad de premios en total y por modalidad, y cantidad de resultados con "Premio pendiente de determinación" (RN-13).
- Usa las entidades existentes de [001]: concurso, modalidad aplicable, números publicados, categoría de premio e información de premios publicada.

### Dependencias

- [001] US5: reglas de comparación y de premios por modalidad (RN-28 a RN-33, RN-49 a RN-54) y textos de resultado.
- [002] y [004]: los sorteos históricos cargados y publicados son el universo de la simulación; sin ellos la simulación es correcta pero informa pocos sorteos.
- [003]: convivencia de las dos interfaces, textos del catálogo y formatos es-AR.
- [005]: patrones de pantalla, paginación común, 20 elementos por página y navegación global.

## Criterios de éxito (Success Criteria) *(obligatorio)*

### Resultados medibles (Measurable Outcomes)

- **SC-001**: Una persona sin cuenta llega desde la navegación principal al resultado de una simulación en menos de 1 minuto y sin iniciar sesión.
- **SC-002**: Para un conjunto de al menos 30 combinaciones de prueba que cubren cada regla de premios por modalidad (incluidos sorteos anteriores y posteriores al 18/06/2024), el 100 % de los renglones coincide con el resultado que una persona obtiene a mano al cotejar la combinación con los números y los premios publicados en el detalle público de cada sorteo, aplicando [001] RN-49 a RN-54.
- **SC-003**: Con alrededor de 1.300 sorteos publicados, el 95 % de las simulaciones muestran su resultado en menos de 2 segundos.
- **SC-004**: El 100 % de los intentos con una combinación o un período inválidos, desde el formulario o desde la dirección, muestra qué corregir y ningún resultado.
- **SC-005**: Abrir la dirección de una simulación en otra ventana, con o sin sesión, muestra el mismo resumen y la misma página del listado en el 100 % de los casos, mientras no cambie la información publicada.
- **SC-006**: Ninguna pantalla de la simulación muestra un total de importes, un importe estimado, un premio de $ 0,00 o de una categoría vacante, una sugerencia de números o información no publicada (0 casos en la revisión manual y en las pruebas).
- **SC-007**: El recorrido completo funciona sin scripts y a 360 px, sin desplazamiento horizontal ni incidencias de accesibilidad críticas o graves, en las dos interfaces.
- **SC-008**: Después de simular, la cantidad de jugadas de un usuario registrado no cambia.

## Supuestos (Assumptions)

- La combinación se ingresa en seis campos numéricos (Clarifications, `/speckit-clarify`). Cada número va en la dirección con su campo, en el orden ingresado. Se aceptan con o sin cero inicial ("7" y "07").
- La simulación no tiene relación con el registro de jugadas: no exige que el sorteo admita jugadas ([001] RN-07) ni aplica el aviso de jugada duplicada ([001] RN-06).
- Un sorteo cuenta como "considerado" si tiene al menos una modalidad aplicable con números publicados, aunque la combinación no obtenga nada en él.
- La cantidad de premios del resumen cuenta renglones del listado (un premio por sorteo y modalidad).
- El renglón no muestra "Corregido el dd/mm/aaaa" ([001] RN-24): el detalle del sorteo, al que enlaza el número de concurso, ya lo informa. Solo se muestra "Información en revisión" (RN-05).
- Los nombres de modalidad y de categoría son los vigentes de la comparación de jugadas (RN-02; hoy, por ejemplo, "TRADICIONAL" y "POZO EXTRA (6 aciertos)"). Los de [001] que usan los ejemplos de esta spec ("Primer Premio", "Premio Revancha", "Siempre Sale (N aciertos)"…) son ilustrativos. En Premio Extra, los aciertos son los del conjunto de [001] RN-31.
- La redacción de la leyenda y de los mensajes de error es provisional; la definitiva queda en el catálogo común, adaptando la de [001] ("tu jugada" → "la combinación").
- Los números de la combinación quedan en el historial del navegador y en la dirección compartida; no se consideran información personal porque no se asocian a ninguna cuenta (Const. IV).
- La entrada nueva de la navegación respeta la navegación global de [005] (§ 4.2 de `ui/patrones.md`), incluido el plegado bajo "Menú" por debajo de 1024 px.
- Con los datos cargados al 13/12/2026 (599 sorteos con Siempre Sale y Premio Extra publicados, de 2020 a 2025), todos tienen publicada la categoría ganadora; la línea de RN-13 solo aparece mientras falten los premios del sorteo más reciente. Si una carga futura de sorteos anteriores trae Siempre Sale sin categoría ganadora, la línea crecerá con cada uno de esos sorteos (quickstart § 4).

## Decisiones pendientes

### D-01 — "Premio pendiente de determinación" en el resumen — **Resuelta (13/12/2026)**

Con RN-11 desaparece el caso por fecha, pero siguen los de Siempre Sale y Premio Extra sin categoría ganadora publicada o con más aciertos que la categoría ganadora ([001] RN-52 d y e, RN-31 d y e), que no van al listado porque no son "Con premio" (RN-03). **Decisión**: el resumen informa su cantidad en una línea, sin detallar cuáles (RN-13).

### D-02 — Premio de una categoría vacante — **Resuelta (13/12/2026)**

La simulación puede alcanzar una categoría que en ese sorteo no tuvo ganadores reales (típicamente, 6 aciertos en el Primer Sorteo o en Revancha con el pozo vacante); en una jugada registrada no ocurre, porque si la jugada ganó, la categoría tuvo ganadores. Mostrar "$ 0,00" diría algo falso y repartir el pozo sería una estimación prohibida ([001] RN-27). **Decisión**: ese renglón no se muestra; solo se listan premios con importe individual publicado mayor que cero, y los de una categoría no vacante con el importe todavía sin publicar, con "Información de premios pendiente de publicación" (RN-12).

### D-03 — Composición del formulario — **Resuelta (13/12/2026)**

**Decisión**: un único formulario con la combinación y el período, y un único botón principal "Simular" (FR-002). El plan propone su composición dentro de `ui/patrones.md` o como composición propia, con aprobación (NFR-006).

## Relación con las especificaciones anteriores

| Spec | Regla o criterio | Cambio |
|------|------------------|--------|
| [001] | RN-33 | Se reemplaza por RN-11 de esta spec: las reglas RN-31 y RN-49 a RN-54 rigen para todos los sorteos cargados, sin límite de fecha. Desaparece el resultado "Premio pendiente de determinación" por fecha; se mantiene el de [001] RN-31 d y e y RN-52 d y e |
| [001] | AC-5.11 | Queda sin efecto; lo reemplaza AC-2.15 de esta spec |
| [001] | RN-27 | Sin cambios. En la simulación se agrega RN-12: un premio de una categoría vacante o de $ 0,00 no se muestra |
| [001] | Casos límite "Información histórica insuficiente para determinar premio" y "Reglas actuales distintas de las históricas" | Quedan sin efecto por la misma razón |
| [001] | US5 (comparación de jugadas) | Hoy no hay efecto práctico: no se pueden registrar jugadas para sorteos ya publicados ([001] RN-07) |
| [005] | Navegación global (§ 4.2 de `ui/patrones.md`) | Se agrega la sección "Simulación" |
| Constitución | Principio VIII ("no se aplican automáticamente las reglas actuales a sorteos históricos cuando no correspondan") | RN-11 aplica las reglas actuales al histórico por decisión expresa del responsable, que declara que corresponden, no de forma automática. El chequeo de constitución del plan debe registrarlo; si se considera una desviación, se resuelve con una enmienda mínima del principio VIII, sin tocar el resto |

RN-11 rige desde que se fusiona esta feature, tanto para la simulación como para la comparación de jugadas.

## Trazabilidad

| Historia | Requisitos | Reglas | Criterios |
|----------|------------|--------|-----------|
| HU-01 | FR-001, FR-002, FR-004, FR-007 a FR-012 | RN-01, RN-03, RN-04, RN-09, RN-10, RN-12, RN-13 | AC-1.1 a AC-1.10; SC-001, SC-006, SC-008 |
| HU-02 | FR-004 a FR-008, FR-013, FR-015 | RN-01, RN-02, RN-05, RN-06, RN-11 a RN-13 | AC-2.1 a AC-2.15; SC-002 |
| HU-03 | FR-002, FR-003, FR-014 | RN-07, RN-08 | AC-3.1 a AC-3.7; SC-004 |
| HU-04 | FR-002, FR-007, FR-010 | RN-07 | AC-4.1 a AC-4.5 |
| HU-05 | FR-009, FR-011, FR-014 | RN-08 | AC-5.1 a AC-5.6; SC-005 |
| Todas | — | — | NFR-001 a NFR-006; SC-003, SC-007 |
