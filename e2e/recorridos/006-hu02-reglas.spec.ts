// [006] HU-02 (T030, quickstart § 3.B): la simulación aplica las reglas de premios de una jugada en
// todo el histórico (AC-2.1 a AC-2.14, RN-11 a RN-13) y la jugada de 2015 de "usuaria" ya no queda
// "pendiente de determinación" (AC-2.15). Una comprobación por fila de quickstart § 3.B, con los
// sorteos y combinaciones de DATOS_006.reglas; cada consulta se acota al día de su sorteo (período
// en la dirección, como las pruebas de la API) para mirar solo los renglones de ese sorteo.
// Contra Django y, detrás de Caddy (E2E_RUTAS_NEXT=/simulacion*), contra Next.js. Solo consulta.
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_006 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";

type Regla = keyof typeof DATOS_006.reglas;
type Renglon = { modalidad: string; aciertos: string; categoria: string; importe: string };

const COLUMNA = { sorteo: 0, fecha: 1, modalidad: 2, aciertos: 3, categoria: 4, importe: 5 } as const;
const PENDIENTE_DETERMINACION = msg("comp.pendiente_determinacion");

/** Fecha del sorteo de una regla, la de `_sorteos_006` de preparar_e2e: los de 2025, uno cada dos
 * días desde el 02/01 (N.º 3240); el de 2015, el 07/06/2015. */
function fechaDe(sorteo: number): string {
  if (sorteo < 3000) return "2015-06-07";
  const dia = new Date(Date.UTC(2025, 0, 2 + 2 * (sorteo - 3240)));
  return dia.toISOString().slice(0, 10);
}

/** La dirección de la simulación de una regla, acotada al día de su sorteo. */
function direccion(regla: Regla): string {
  const { sorteo, combinacion } = DATOS_006.reglas[regla];
  const dia = fechaDe(sorteo);
  const parametros = new URLSearchParams(combinacion.map((n, i) => [`n${i + 1}`, String(n).padStart(2, "0")]));
  parametros.set("desde", dia);
  parametros.set("hasta", dia);
  return `/simulacion/?${parametros}`;
}

/** Valor (`dd`) de un dato del resumen por su rótulo exacto. */
function dato(page: Page, rotulo: string) {
  return page
    .locator("main [data-lista-datos] dt")
    .filter({ hasText: new RegExp(`^\\s*${rotulo}\\s*$`) })
    .locator("xpath=following-sibling::dd[1]");
}

/** Simula la regla y devuelve los renglones de la tabla (ninguno si está el estado vacío). */
async function simular(page: Page, regla: Regla): Promise<Renglon[]> {
  await page.goto(direccion(regla));
  await expect(page.getByRole("heading", { level: 2, name: msg("sim.resumen") })).toBeVisible();
  // Una regla, un sorteo: el período lo aísla (AC-4.5).
  await expect(dato(page, msg("sim.dato_sorteos"))).toHaveText(/^\s*1\s*$/);
  const filas = await page.locator("main table tbody tr").evaluateAll((trs) =>
    trs.map((tr) => Array.from(tr.querySelectorAll("td"), (td) => (td.textContent ?? "").replace(/\s+/g, " ").trim())),
  );
  const { sorteo } = DATOS_006.reglas[regla];
  // El catálogo une "N.º" y el número con un espacio sin corte; las celdas se normalizan igual.
  const numero = msg("rot.numero_sorteo", { numero: sorteo }).replace(/\s+/g, " ");
  for (const f of filas) expect(f[COLUMNA.sorteo], "renglón de otro sorteo").toBe(numero);
  return filas.map((f) => ({
    modalidad: f[COLUMNA.modalidad],
    aciertos: f[COLUMNA.aciertos],
    categoria: f[COLUMNA.categoria],
    importe: f[COLUMNA.importe],
  }));
}

/** El total de premios del resumen coincide con los renglones y sin pendientes no hay línea. */
async function resumenCoherente(page: Page, renglones: Renglon[], pendientes = 0) {
  await expect(dato(page, msg("sim.dato_premios"))).toContainText(new RegExp(`^\\s*${renglones.length}(\\s|$)`));
  const linea = pendientes === 1 ? msg("sim.pendientes_uno") : msg("sim.pendientes", { n: pendientes });
  if (pendientes > 0) await expect(page.locator("main").getByText(linea, { exact: true })).toBeVisible();
  else await expect(page.locator("main").getByText(/no se pud(o|ieron) determinar/)).toHaveCount(0);
  if (renglones.length === 0) {
    await expect(page.locator('main [data-estado-vacio="sin_resultados"] h3')).toHaveText(msg("sim.sin_premios_uno"));
  }
  await expect(page.locator("main")).not.toContainText(PENDIENTE_DETERMINACION);
}

async function revisar(page: Page, proyecto: string) {
  if (proyecto !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
}

const pesos = (texto: string) => `$ ${texto}`;

test("AC-2.1: 6 aciertos en el Primer Sorteo de 2015 dan 'Primer Premio' con su importe", async ({ page }) => {
  const renglones = await simular(page, "primerPremio2015");
  expect(renglones).toEqual([
    { modalidad: "TRADICIONAL", aciertos: msg("rot.n_aciertos", { n: 6 }), categoria: "Primer Premio", importe: pesos("250.000.000,00") },
  ]);
  await resumenCoherente(page, renglones);
});

test("AC-2.2: 5 aciertos en Revancha no dan renglón de Revancha", async ({ page }) => {
  const renglones = await simular(page, "revanchaCinco");
  expect(renglones.filter((r) => r.modalidad === "REVANCHA")).toEqual([]);
  await resumenCoherente(page, renglones);
});

test("AC-2.3: 3 + 3 aciertos en Primer Sorteo y La Segunda no dan ningún renglón", async ({ page }) => {
  const renglones = await simular(page, "tresMasTres");
  expect(renglones).toEqual([]);
  await resumenCoherente(page, renglones);
});

test("AC-2.4: premio en dos modalidades del mismo sorteo, dos renglones", async ({ page }) => {
  const renglones = await simular(page, "dosModalidades");
  expect(renglones).toEqual([
    { modalidad: "TRADICIONAL", aciertos: msg("rot.n_aciertos", { n: 4 }), categoria: "Tercer Premio", importe: pesos("9.500,00") },
    { modalidad: "LA SEGUNDA", aciertos: msg("rot.n_aciertos", { n: 5 }), categoria: "Segundo Premio", importe: pesos("1.250.000,00") },
  ]);
  await resumenCoherente(page, renglones);
  await expect(dato(page, msg("sim.dato_premios"))).toContainText(msg("sim.premios_modalidad", { modalidad: "TRADICIONAL", n: 1 }));
  await expect(dato(page, msg("sim.dato_premios"))).toContainText(msg("sim.premios_modalidad", { modalidad: "LA SEGUNDA", n: 1 }));
});

test("AC-2.5: premio con importe sin publicar, con el texto de información pendiente", async ({ page }) => {
  const renglones = await simular(page, "importePendiente");
  expect(renglones.map((r) => [r.modalidad, r.categoria, r.importe])).toEqual([
    ["TRADICIONAL", "Primer Premio", msg("rot.premios_pendientes")],
    ["LA SEGUNDA", "Tercer Premio", msg("rot.premios_pendientes")],
  ]);
  await resumenCoherente(page, renglones);
});

test("AC-2.6: una modalidad en Borrador no aporta renglones", async ({ page }) => {
  const renglones = await simular(page, "borrador");
  expect(renglones).toEqual([]);
  await resumenCoherente(page, renglones);
});

test("AC-2.7: una modalidad en revisión da su renglón con 'Información en revisión'", async ({ page }, info) => {
  const renglones = await simular(page, "enRevision");
  expect(renglones.map((r) => [r.modalidad, r.aciertos, r.importe])).toEqual([
    ["TRADICIONAL", msg("rot.n_aciertos", { n: 6 }), pesos("250.000.000,00")],
  ]);
  const categoria = page.locator("main table tbody tr").first().locator("td").nth(COLUMNA.categoria);
  await expect(categoria).toContainText("Primer Premio");
  // ui/patrones.md § 5.6 y § 4.5: la insignia única del estado "En revisión", debajo de la categoría.
  await expect(categoria.locator("[data-insignia]")).toHaveText(msg("rot.en_revision"));
  await resumenCoherente(page, renglones);
  await revisar(page, info.project.name);
});

test("AC-2.8: Premio Extra sin sus tres extracciones no da renglón", async ({ page }) => {
  const renglones = await simular(page, "extraIncompleto");
  expect(renglones.filter((r) => r.modalidad === "POZO EXTRA")).toEqual([]);
  await resumenCoherente(page, renglones);
});

test("AC-2.9: seis números repartidos en el conjunto dan el renglón de Premio Extra", async ({ page }) => {
  const renglones = await simular(page, "extraRepartido");
  expect(renglones.map((r) => [r.modalidad, r.aciertos, r.importe])).toEqual([
    ["POZO EXTRA", msg("rot.n_aciertos", { n: 6 }), pesos("4.500.000,00")],
  ]);
  expect(renglones[0]?.categoria).toContain("(6 aciertos)");
  await resumenCoherente(page, renglones);
});

test("AC-2.10: 6 aciertos en Revancha con Premio Extra: Revancha sí, Premio Extra no", async ({ page }) => {
  const renglones = await simular(page, "revanchaConExtra");
  expect(renglones).toEqual([
    { modalidad: "REVANCHA", aciertos: msg("rot.n_aciertos", { n: 6 }), categoria: "Premio Revancha", importe: pesos("80.000.000,00") },
  ]);
  await resumenCoherente(page, renglones);
});

test("AC-2.11: Siempre Sale con ganadora de 5 da '(5 aciertos)'; con ganadora de 6, nada", async ({ page }) => {
  const cinco = await simular(page, "siempreSaleCinco");
  expect(cinco.map((r) => [r.modalidad, r.aciertos, r.importe])).toEqual([
    ["SIEMPRE SALE", msg("rot.n_aciertos", { n: 5 }), pesos("4.500.000,00")],
  ]);
  expect(cinco[0]?.categoria).toContain("(5 aciertos)");
  await resumenCoherente(page, cinco);

  const seis = await simular(page, "siempreSaleGanadoraSeis");
  expect(seis).toEqual([]);
  await resumenCoherente(page, seis);
});

test("AC-2.12: Siempre Sale sin categoría ganadora: sin renglón y la línea de pendientes", async ({ page }, info) => {
  const renglones = await simular(page, "siempreSaleSinGanadora");
  expect(renglones).toEqual([]);
  // RN-13: texto común al pie del resumen, sin insignia ni color de alerta.
  await resumenCoherente(page, renglones, 1);
  const linea = page.locator("main").getByText(msg("sim.pendientes_uno"), { exact: true });
  await expect(linea.locator("[data-insignia]")).toHaveCount(0);
  await expect(page.locator("main [role=alert]")).toHaveCount(0);
  await revisar(page, info.project.name);
});

test("AC-2.14: 6 aciertos con la categoría vacante no dan renglón ni cuentan", async ({ page }) => {
  const renglones = await simular(page, "vacante");
  expect(renglones).toEqual([]);
  await expect(dato(page, msg("sim.dato_premios"))).toHaveText(/^\s*0\s*$/);
  await resumenCoherente(page, renglones);
});

test("AC-2.15: la jugada de 2015 registrada antes de publicar muestra su premio", async ({ page }) => {
  const { perfil, sorteo } = DATOS_006.jugada2015;
  await ingresarComo(page, perfil, "/mis-jugadas/");
  await page
    .locator("main tbody tr")
    .getByRole("link", { name: msg("rot.numero_sorteo", { numero: sorteo }), exact: true })
    .click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(msg("rot.jugada_del_sorteo", { numero: sorteo }));
  await expect(page.locator("main")).not.toContainText(PENDIENTE_DETERMINACION);
  await expect(page.locator("main")).toContainText(msg("comp.con_premio", { categoría: "Primer Premio" }));
});
