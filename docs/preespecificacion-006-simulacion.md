# Simulación de una combinación contra el histórico

- **Responsable**: Juan Quispe - Responsable del proyecto· 
- **Fecha**: 13/12/2026
- **Estado**: decisiones del responsable incorporadas (13/12/2026); lista para `/speckit-specify`
- **Depende de**: [001] comparación de jugadas (US5, RN-28 a RN-33, RN-49 a RN-54), [002] y [004] (datos históricos cargados), [003] convivencia Django / Next.js, [005] patrones de pantalla y listado público en páginas de 20.
- **Modifica**: [001] RN-33 (ver § 6).

---

## 1. Propósito

Cualquier persona, con o sin cuenta, ingresa seis números y la aplicación le informa en qué sorteos del histórico publicado esa combinación **habría obtenido premio**: número y fecha del sorteo, modalidad, categoría y cuánto habría ganado en esa fecha (importe individual publicado). El histórico abarca los sorteos publicados desde 2014 y, si se consiguen, también los anteriores.

Es una consulta **informativa y descriptiva** sobre sorteos pasados. No es una apuesta, no registra una jugada, no predice resultados y no recomienda números (Const. III, V y VIII; [001] RN-47).

## 2. Actores

| Actor | Puede simular | Diferencias |
|-------|---------------|-------------|
| Visitante (sin cuenta) | Sí, sin iniciar sesión | Ninguna |
| Usuario registrado | Sí | Ninguna: la simulación no se guarda ni se asocia a su cuenta |
| Administrador | Sí | Ninguna: ve lo mismo que el público (solo datos publicados) |

## 3. Qué hace

1. **Acceso**: nueva entrada **"Simulación"** en la navegación principal, visible para todos.
2. **Ingreso de la combinación**: seis números entre 00 y 45, distintos entre sí, con las mismas reglas y mensajes de error que el registro de jugadas ([001] RN-01, RN-02 y RN-03, con la redacción adaptada a la simulación).
3. **Período**: por defecto, todo el histórico. Opcionalmente, un período personalizado con "Fecha desde" y "Fecha hasta" (fecha del sorteo).
4. **Universo de sorteos**: los del período elegido con al menos una modalidad **publicada**. Nunca se usan datos en Borrador ni Observado, ni información que el público no puede ver.
5. **Evaluación**: para cada sorteo y cada modalidad publicada, la combinación se evalúa **exactamente como una jugada registrada** en la comparación de [001] US5: aciertos por extracción sin sumarlos entre extracciones, categorías por modalidad, Siempre Sale y Premio Extra con su categoría ganadora publicada, exclusión del Premio Extra por 6 aciertos (RN-53) y premios en varias modalidades del mismo sorteo por separado (RN-54). Por la modificación de RN-33 (§ 6), esas reglas valen para todos los sorteos, sin importar la fecha.
6. **Resultado**:
   - Un **resumen**: período considerado (el elegido o el del histórico completo), cantidad de sorteos considerados y cuántos premios obtuvo la combinación (en total y por modalidad). **No se suman importes.**
   - Un **listado de premios**: solo los sorteos y modalidades con resultado "Con premio". Un renglón por sorteo y modalidad, con el número de concurso (enlaza al detalle público del sorteo), la fecha, la modalidad, los aciertos, la categoría y el **importe individual publicado**. Si ese importe no está publicado, el renglón dice "Información de premios pendiente de publicación" (RN-27). El listado va del sorteo más reciente al más antiguo, en **páginas de 20** como el listado público de [005].
   - Si la combinación nunca obtuvo premio en el período: un mensaje que lo dice junto con la cantidad de sorteos considerados.
   - La leyenda: "Simulación sobre sorteos pasados. No predice resultados futuros." (redacción a definir en el catálogo).
7. **Dirección compartible**: el formulario se envía por **GET**. Los seis números, el período y la página quedan en la dirección, así que el resultado se puede recargar o compartir y la pantalla funciona sin scripts. Los números quedan en el historial del navegador.
8. **Interfaz**: se implementa en **Django y en Next.js**, con el mismo marcado, rol y nombre accesible en ambas (convivencia de [003]).
9. **Formato**: números con dos dígitos, importes en pesos con formato es-AR y fechas dd/mm/aaaa (Const. VII).

## 4. Fuera de alcance

- Sumar los importes o mostrar un total ganado.
- Mostrar aciertos sin premio o "la mejor coincidencia".
- Simular desde una jugada del historial de un usuario registrado.
- Guardar simulaciones, llevar un historial de simulaciones o guardar "combinaciones favoritas".
- Convertir una simulación en una jugada registrada.
- Generar números al azar, sugerir combinaciones o calificar números ("calientes", "fríos").
- Ajustar importes por inflación o expresarlos en moneda de otra fecha.
- Calcular o estimar importes no publicados (RN-27).
- Simular contra sorteos o modalidades sin publicar.
- Simular varias combinaciones a la vez o combinaciones de más de seis números (jugadas múltiples).

## 5. Reglas de negocio propuestas (a numerar en la spec)

- **RS-01**: la simulación usa solo información publicada, la misma que ve el público en la consulta de resultados.
- **RS-02**: cada sorteo y modalidad se evalúa con las mismas reglas y los mismos textos que la comparación de una jugada registrada ([001] RN-28 a RN-32, RN-49 a RN-54, y RN-33 modificada). Si esas reglas cambian, la simulación cambia con ellas.
- **RS-03**: el listado incluye solo los resultados "Con premio". No informa aciertos sin premio ni la mejor coincidencia.
- **RS-04**: no se suman importes. Cada premio muestra el importe individual publicado para ese sorteo, en pesos de su fecha.
- **RS-05**: una modalidad publicada con el aviso "Información en revisión" se incluye con ese aviso (RN-24, RN-29).
- **RS-06**: el Premio Extra de un sorteo solo se evalúa si sus tres extracciones están publicadas (AC-5.29). Si falta alguna, ese Premio Extra no se considera y no se informa ningún resultado parcial.
- **RS-07**: por defecto el período es todo el histórico. "Fecha desde" y "Fecha hasta" son opcionales, se pueden usar por separado o juntas e incluyen ambos extremos. Si "Fecha desde" es posterior a "Fecha hasta", se informa el error y no se muestra ningún resultado.
- **RS-08**: la combinación, el período y la página van en la dirección. Valores inválidos en la dirección producen los mismos mensajes que el formulario.
- **RS-09**: la simulación no se guarda ni queda asociada a ninguna cuenta.
- **RS-10**: no se muestra ninguna sugerencia, predicción ni calificación de números.

## 6. Modificación de [001] RN-33

**Texto vigente**: las reglas RN-31 y RN-49 a RN-54 rigen para los concursos con fecha del sorteo igual o posterior al 18/06/2024; para los anteriores, el resultado de premio es "Premio pendiente de determinación".

**Decisión del responsable (13/12/2026)**: la aplicación contiene datos publicados desde 2014 y, si es posible, anteriores. Ninguna regla debe impedir determinar los premios de esos sorteos. Las reglas RN-31 y RN-49 a RN-54 rigen para **todos los sorteos cargados, sin límite de fecha**. Cada sorteo se evalúa en las modalidades que tiene cargadas como aplicables (RN-13), así que una modalidad que no existía en un sorteo no se evalúa. El responsable declara que esas categorías corresponden a todo el histórico.

**Efectos**:
- La comparación de jugadas registradas se rige por la misma regla. Hoy no hay efecto práctico, porque no se pueden registrar jugadas para sorteos ya publicados (RN-07).
- AC-5.11 de [001] queda sin efecto o se reescribe.
- Const. VIII: la regla actual se aplica por decisión expresa del responsable, no de forma automática. El chequeo de constitución del plan debe registrarlo. Si se considera una desviación, se resuelve con una enmienda mínima del principio VIII, sin tocar el resto.

## 7. Criterios de aceptación borradores (Const. VI)

- **Dado** un visitante sin sesión, **cuando** elige "Simulación" en la navegación principal, ingresa seis números válidos y confirma, **entonces** ve el resumen con el período y la cantidad de sorteos considerados y el listado de premios, sin que se le pida iniciar sesión.
- **Dado** una combinación que en el concurso N.º X tuvo 6 aciertos en Revancha, con importe individual publicado, **cuando** se simula, **entonces** el listado muestra "N.º X, dd/mm/aaaa, Revancha, 6 aciertos, Premio Revancha, $ …" y el número de concurso lleva al detalle público del sorteo.
- **Dado** un sorteo de 2015 en el que la combinación tiene 6 aciertos en el Primer Sorteo, **cuando** se simula, **entonces** ese sorteo figura con el Primer Premio y su importe publicado, no como "Premio pendiente de determinación" (RN-33 modificada).
- **Dado** una combinación con 5 aciertos en Revancha en algún sorteo, **cuando** se simula, **entonces** ese sorteo no figura en el listado por Revancha (RN-51).
- **Dado** una combinación con premio en dos modalidades del mismo sorteo, **cuando** se simula, **entonces** el listado muestra un renglón por cada modalidad (RN-54).
- **Dado** un premio cuyo importe individual no está publicado, **cuando** se simula, **entonces** el renglón muestra "Información de premios pendiente de publicación" y ningún importe estimado (RN-27).
- **Dado** cualquier simulación con premios, **cuando** se muestra el resultado, **entonces** no aparece ningún total ni suma de importes.
- **Dado** una combinación que nunca obtuvo premio en el período, **cuando** se simula, **entonces** ve un mensaje que lo indica y la cantidad de sorteos considerados, sin mostrar aciertos ni la mejor coincidencia.
- **Dado** que se elige "Fecha desde" 01/01/2020 y "Fecha hasta" 31/12/2021, **cuando** se simula, **entonces** solo figuran premios de sorteos de esas fechas y el resumen muestra ese período. **Dado** que "Fecha desde" es posterior a "Fecha hasta", **cuando** se intenta simular, **entonces** ve qué debe corregir y no se muestra ningún resultado.
- **Dado** una simulación con más de 20 premios, **cuando** se muestra el listado, **entonces** aparecen 20 por página con la paginación numerada, y al cambiar de página se conservan los números y el período.
- **Dado** el resultado de una simulación, **cuando** se copia la dirección y se abre en otra ventana, **entonces** se ve el mismo resultado.
- **Dado** que se ingresan cinco números, un número repetido o un número fuera de 00 a 45, en el formulario o en la dirección, **cuando** se intenta simular, **entonces** ve qué debe corregir y no se muestra ningún resultado.
- **Dado** un sorteo con alguna modalidad en Borrador u Observado, **cuando** se simula, **entonces** esa modalidad no aporta resultados.
- **Dado** un usuario registrado, **cuando** simula y luego revisa "Mis jugadas", **entonces** no aparece ninguna jugada nueva.
- **Dado** cualquier simulación, **cuando** se muestran los resultados, **entonces** se acompaña de la leyenda de que es una consulta sobre sorteos pasados que no predice resultados.
- **Dado** un navegador sin scripts o una pantalla de 360 px, **cuando** se simula, **entonces** el recorrido completo funciona y no hay desplazamiento horizontal, tanto en la versión Django como en la de Next.js.

## 8. Decisiones del responsable (13/12/2026)

| # | Pregunta | Decisión |
|---|----------|----------|
| 1 | Sorteos anteriores al 18/06/2024 ([001] RN-33) | Los datos van desde 2014 (y antes si es posible). Se modifica RN-33: las reglas actuales valen para todo el histórico (§ 6) |
| 2 | Total ganado | No se suma. Se informa cada sorteo y cuánto habría ganado en su fecha |
| 3 | Aciertos sin premio | No se muestran, tampoco la mejor coincidencia. Solo los sorteos con premio |
| 4 | Filtro por período | Período personalizado opcional con "Fecha desde" y "Fecha hasta". Por defecto, todo el histórico |
| 5 | Ubicación y nombre | Nueva entrada "Simulación" en la navegación principal |
| 6 | Interfaz | Django y Next.js |
| 7 | Dirección compartible | Sí, con un formulario GET que funciona sin scripts |
| 8 | Simular desde una jugada propia | Fuera de alcance en esta versión |
| 9 | Paginación | Páginas de 20, como el listado público de [005] |

### Punto abierto para `/speckit-clarify`

- **Resultados "Premio pendiente de determinación".** Con la modificación de RN-33 desaparece el caso por fecha. Siguen existiendo los casos de Siempre Sale y Premio Extra sin categoría ganadora publicada o con más aciertos que la categoría ganadora (RN-52 d y e, RN-31). Por la decisión 3 no van al listado, porque no son "Con premio". Falta decidir si el resumen informa cuántos sorteos quedaron sin poder determinarse. *(Recomendado: sí, una línea en el resumen, para no ocultar información incompleta; Const. VIII.)*

## 9. Restricciones del proyecto que aplican

- Toda la pantalla funciona sin scripts, desde 360 px, con contraste AA en ambos temas (NFR-007).
- Composición según `ui/patrones.md`: formulario de consulta pública con `Filtros` ("Aplicar filtros", sin envío automático), resumen y listado con `Pagination`. Un solo botón principal. Fechas con `<input type="date">`, sin `showPicker()`.
- Textos del catálogo `dominio/mensajes.py`; formatos es-AR con los filtros de Django y `lib/formato.ts`.
- Nada se guarda: la evaluación se calcula en cada consulta, como el resto de las comparaciones.
- Propuesta no funcional, a confirmar en la spec: con todo el histórico cargado (desde 2014, unos 1.300 sorteos), el resultado se muestra en menos de 2 segundos.
