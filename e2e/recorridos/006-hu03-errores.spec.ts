// [006] HU-03 (T037, quickstart § 3.C): qué corregir cuando la combinación o el período no son
// válidos (AC-3.1 a AC-3.7, FR-003, RN-07, RN-08), con los errores de la rejilla de 6 de
// ui/patrones.md § 5.6: resumen arriba (role="alert", sim.errores_resumen y un enlace por campo con
// error), cada campo con error con aria-invalid="true" y aria-describedby hacia su mensaje, y los
// mensajes debajo de la rejilla, una línea por campo que empieza por su nombre ("Número 5: El 07 ya
// está en la combinación") con el icono circle-x. Con errores no hay resumen ni listado y lo
// ingresado se conserva. El proyecto "sin-scripts" corre los mismos casos: los mensajes son los
// mismos con y sin scripts (AC-3.7). Contra Django y, detrás de Caddy (E2E_RUTAS_NEXT=/simulacion*),
// contra Next.js. Solo consulta.
//
// Las aserciones sobre los campos "Fecha desde" / "Fecha hasta" (aria-invalid, mensaje junto al
// campo, enlace del resumen, envío desde el formulario) esperan el fieldset "Período (opcional)" de
// [006] US4 (T043): hasta entonces las fechas inválidas solo se escriben en la dirección.
import { expect, type Locator, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { COMBINACION_CON_PREMIOS } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";

const RUTA = "/simulacion/";
const NUMEROS = ["n1", "n2", "n3", "n4", "n5", "n6"] as const;
const BASE = COMBINACION_CON_PREMIOS.map((n) => String(n).padStart(2, "0")); // 03 07 11 15 28 42

type Campo = (typeof NUMEROS)[number] | "desde" | "hasta";
type ErrorCampo = { campo: Campo; mensaje: string };
type Caso = { nombre: string; criterio: string; valores: string[]; errores: ErrorCampo[] };

const escapar = (texto: string) => texto.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** La combinación base con algunos campos cambiados (índice 0 = "Número 1"). */
function combinacion(cambios: Record<number, string>): string[] {
  return BASE.map((valor, i) => cambios[i] ?? valor);
}

/** Casos de la combinación (quickstart § 3.C.1 a 3.C.3), del formulario y de la dirección. */
const CASOS: Caso[] = [
  {
    nombre: "un campo vacío",
    criterio: "AC-3.1",
    valores: combinacion({ 2: "" }),
    errores: [{ campo: "n3", mensaje: msg("sim.falta_numero", { n: 3 }) }],
  },
  {
    nombre: "un número repetido con otra escritura (07 y 7)",
    criterio: "AC-3.2",
    valores: combinacion({ 1: "07", 4: "7" }),
    errores: [{ campo: "n5", mensaje: msg("sim.repetido", { nn: "07" }) }],
  },
  {
    nombre: "un número fuera de rango (50)",
    criterio: "AC-3.3",
    valores: combinacion({ 5: "50" }),
    errores: [{ campo: "n6", mensaje: msg("jugada.fuera_de_rango") }],
  },
  {
    nombre: "un texto en lugar de un número (ab)",
    criterio: "AC-3.3",
    valores: combinacion({ 0: "ab" }),
    errores: [{ campo: "n1", mensaje: msg("jugada.fuera_de_rango") }],
  },
  {
    nombre: "varios errores a la vez",
    criterio: "AC-3.1 a AC-3.3",
    valores: ["", "07", "11", "ab", "7", "50"],
    errores: [
      { campo: "n1", mensaje: msg("sim.falta_numero", { n: 1 }) },
      { campo: "n4", mensaje: msg("jugada.fuera_de_rango") },
      { campo: "n5", mensaje: msg("sim.repetido", { nn: "07" }) },
      { campo: "n6", mensaje: msg("jugada.fuera_de_rango") },
    ],
  },
];

const ROTULOS: Record<Campo, string> = {
  ...(Object.fromEntries(NUMEROS.map((c, i) => [c, msg("sim.numero_n", { n: i + 1 })])) as Record<
    (typeof NUMEROS)[number],
    string
  >),
  desde: msg("listado.fecha_desde"),
  hasta: msg("listado.fecha_hasta"),
};

const campo = (page: Page, nombre: Campo) => page.getByLabel(ROTULOS[nombre], { exact: true });
const resumenDeErrores = (page: Page) =>
  page.locator("main").getByRole("alert").filter({ hasText: msg("sim.errores_resumen") });
/** Lo que está fuera del resumen de errores (sus enlaces pueden repetir el texto del mensaje). */
const fueraDelResumen = (page: Page) => page.locator("xpath=//main//*[not(ancestor-or-self::*[@role='alert'])]");

/** Dirección de una consulta como la arma el formulario (n1…n6 tal cual y, opcional, el período). */
function direccion(valores: readonly string[], periodo: { desde?: string; hasta?: string } = {}) {
  const parametros = new URLSearchParams(valores.map((v, i) => [`n${i + 1}`, v]));
  if (periodo.desde !== undefined) parametros.set("desde", periodo.desde);
  if (periodo.hasta !== undefined) parametros.set("hasta", periodo.hasta);
  return `${RUTA}?${parametros}`;
}

/** Completa los seis campos tal cual y pulsa "Simular". */
async function enviar(page: Page, valores: readonly string[]) {
  for (const [i, valor] of valores.entries()) await campo(page, NUMEROS[i]).fill(valor);
  await page.getByRole("button", { name: msg("sim.simular") }).click();
}

/** FR-003, AC-3.1 a AC-3.5: ningún resultado mientras haya un error. */
async function sinResultado(page: Page) {
  const main = page.locator("main");
  await expect(main.getByRole("heading", { level: 2, name: msg("sim.resumen"), exact: true })).toHaveCount(0);
  await expect(main.getByRole("heading", { level: 2, name: msg("sim.titulo_premios"), exact: true })).toHaveCount(0);
  await expect(main.locator("[data-lista-datos]")).toHaveCount(0);
  await expect(main.getByRole("table")).toHaveCount(0);
  await expect(main.locator("[data-estado-vacio]")).toHaveCount(0);
}

/** AC-3.6: los valores ingresados quedan en los campos, sin reescribirlos ("7" sigue siendo "7"). */
async function valoresConservados(page: Page, valores: readonly string[]) {
  for (const [i, valor] of valores.entries()) await expect(campo(page, NUMEROS[i])).toHaveValue(valor);
}

/** Resumen de arriba: role="alert", sim.errores_resumen y un enlace por campo con error, en el orden
 * del formulario, que lleva a ese campo. Queda arriba de la combinación. */
async function resumenConEnlaces(page: Page, errores: readonly ErrorCampo[]) {
  const resumen = resumenDeErrores(page);
  await expect(resumen).toBeVisible();
  const enlaces = resumen.getByRole("link");
  await expect(enlaces).toHaveCount(errores.length);
  for (const [i, e] of errores.entries()) {
    const id = await campo(page, e.campo).getAttribute("id");
    expect(id, `${ROTULOS[e.campo]} tiene id para el enlace del resumen`).toBeTruthy();
    await expect(enlaces.nth(i)).toHaveAttribute("href", new RegExp(`#${escapar(id ?? "")}$`));
  }
  const grupo = await page.getByRole("group", { name: msg("sim.combinacion") }).boundingBox();
  const caja = await resumen.boundingBox();
  expect(caja!.y + caja!.height, "el resumen de errores va arriba de la combinación").toBeLessThanOrEqual(grupo!.y);
}

/** Cada campo con error: aria-invalid="true" y aria-describedby hacia su mensaje. */
async function campoMarcado(page: Page, e: ErrorCampo) {
  const control = campo(page, e.campo);
  await expect(control).toHaveAttribute("aria-invalid", "true");
  await expect(control).toHaveAccessibleDescription(new RegExp(escapar(e.mensaje)));
}

/** La línea "Número 5: El 07 ya está en la combinación", fuera del resumen de arriba. */
function lineaDeError(page: Page, e: ErrorCampo): Locator {
  return page
    .locator("main")
    .getByText(`${ROTULOS[e.campo]}: ${e.mensaje}`)
    .and(fueraDelResumen(page));
}

/** ui/patrones.md § 5.6: los mensajes de la combinación van debajo de la rejilla (no dentro de cada
 * celda), una línea por campo con el icono circle-x, y los campos sin error no quedan marcados. */
async function erroresDeLaCombinacion(page: Page, errores: readonly ErrorCampo[]) {
  await resumenConEnlaces(page, errores);
  const cajas = await Promise.all(NUMEROS.map((c) => campo(page, c).boundingBox()));
  const pieDeLaRejilla = Math.max(...cajas.map((c) => c!.y + c!.height));
  for (const e of errores) {
    await campoMarcado(page, e);
    const linea = lineaDeError(page, e);
    await expect(linea).toHaveCount(1);
    await expect(linea).toBeVisible();
    expect((await linea.boundingBox())!.y, `${ROTULOS[e.campo]}: mensaje debajo de la rejilla`).toBeGreaterThanOrEqual(
      pieDeLaRejilla,
    );
    // El icono circle-x: un SVG decorativo dentro de la línea o junto al texto.
    const icono = linea.locator(
      "xpath=descendant::*[local-name()='svg'] | preceding-sibling::*[local-name()='svg'] | following-sibling::*[local-name()='svg']",
    );
    await expect(icono).toHaveCount(1);
    await expect(icono).toHaveAttribute("aria-hidden", "true");
  }
  const conError = new Set(errores.map((e) => e.campo));
  for (const c of NUMEROS.filter((n) => !conError.has(n))) {
    await expect(campo(page, c)).not.toHaveAttribute("aria-invalid", "true");
  }
}

/** Errores de "Fecha desde" / "Fecha hasta": el mensaje junto a su campo (§ 3.3). Espera T043. */
async function errorDeFecha(page: Page, e: ErrorCampo) {
  await expect(resumenDeErrores(page)).toBeVisible();
  await expect(page.locator("main").getByText(e.mensaje).and(fueraDelResumen(page))).toBeVisible();
  // Desde aquí, con el fieldset "Período (opcional)" de T043.
  await expect(page.getByRole("group", { name: msg("sim.periodo") })).toBeVisible();
  await resumenConEnlaces(page, [e]);
  await campoMarcado(page, e);
  const ids = ((await campo(page, e.campo).getAttribute("aria-describedby")) ?? "").split(/\s+/).filter(Boolean);
  const mensajes = page.locator(ids.map((id) => `[id="${id}"]`).join(", ") || "#sin-descripcion");
  await expect(mensajes.filter({ hasText: e.mensaje })).toBeVisible();
}

async function revisar(page: Page, proyecto: string) {
  expect(await principalesVisibles(page), "'Simular' sigue siendo el único principal").toBe(1);
  if (proyecto !== "sin-scripts") await sinIncidenciasGraves(page); // axe necesita scripts
  await sinDesplazamientoHorizontal(page);
}

for (const caso of CASOS) {
  test(`${caso.nombre}: mensajes debajo de la rejilla, sin resultado y lo mismo desde la dirección (${caso.criterio}, AC-3.6, AC-3.7)`, async ({
    page,
  }, info) => {
    await page.goto(RUTA);
    await enviar(page, caso.valores);
    await erroresDeLaCombinacion(page, caso.errores);
    await valoresConservados(page, caso.valores);
    await sinResultado(page);
    await revisar(page, info.project.name);
    const desdeElFormulario = await page.locator("main").innerText();

    // AC-3.6: la misma dirección escrita a mano muestra los mismos mensajes y conserva lo ingresado.
    await page.goto(direccion(caso.valores));
    await erroresDeLaCombinacion(page, caso.errores);
    await valoresConservados(page, caso.valores);
    await sinResultado(page);
    expect(await page.locator("main").innerText(), "los mismos mensajes que con el formulario").toBe(desdeElFormulario);
  });
}

test("fechas invertidas en la dirección: el mensaje junto a 'Fecha hasta' y sin resultado (AC-3.4, AC-3.6)", async ({
  page,
}, info) => {
  await page.goto(direccion(BASE, { desde: "2021-12-31", hasta: "2020-01-01" }));
  await errorDeFecha(page, { campo: "hasta", mensaje: msg("sim.periodo_invertido") });
  await valoresConservados(page, BASE);
  await sinResultado(page);
  await revisar(page, info.project.name);
});

for (const fecha of [
  { texto: "2020-02-31", mensaje: msg("fecha.inexistente", { fecha: "31/02/2020" }), nombre: "una fecha inexistente" },
  { texto: "ayer", mensaje: msg("gral.fecha_invalida"), nombre: "un texto que no es fecha" },
]) {
  test(`${fecha.nombre} en la dirección: qué corregir, sin resultado y con los números conservados (AC-3.5, AC-3.6)`, async ({
    page,
  }, info) => {
    await page.goto(direccion(BASE, { desde: fecha.texto }));
    // El valor de un <input type="date"> no admite una fecha imposible: el navegador lo deja vacío;
    // lo que se conserva y se comprueba son los seis números.
    await errorDeFecha(page, { campo: "desde", mensaje: fecha.mensaje });
    await valoresConservados(page, BASE);
    await sinResultado(page);
    await revisar(page, info.project.name);
  });
}

test("fechas invertidas desde el formulario: el mismo mensaje que por la dirección (AC-3.4, AC-3.7; espera T043)", async ({
  page,
}) => {
  await page.goto(RUTA);
  await campo(page, "desde").fill("2021-12-31");
  await campo(page, "hasta").fill("2020-01-01");
  await enviar(page, BASE);
  await errorDeFecha(page, { campo: "hasta", mensaje: msg("sim.periodo_invertido") });
  await expect(campo(page, "desde")).toHaveValue("2021-12-31");
  await expect(campo(page, "hasta")).toHaveValue("2020-01-01");
  await valoresConservados(page, BASE);
  await sinResultado(page);
  const desdeElFormulario = await page.locator("main").innerText();
  await page.goto(direccion(BASE, { desde: "2021-12-31", hasta: "2020-01-01" }));
  expect(await page.locator("main").innerText()).toBe(desdeElFormulario);
});

test("con un error en los números, las fechas válidas escritas como dd/mm/aaaa quedan en sus campos (AC-3.6, RN-08)", async ({
  page,
}, info) => {
  const valores = combinacion({ 0: "" });
  await page.goto(direccion(valores, { desde: "01/01/2020", hasta: "31/12/2021" }));
  await erroresDeLaCombinacion(page, [{ campo: "n1", mensaje: msg("sim.falta_numero", { n: 1 }) }]);
  // El <input type="date"> solo admite AAAA-MM-DD: el período no se pierde al corregir.
  await expect(campo(page, "desde")).toHaveValue("2020-01-01");
  await expect(campo(page, "hasta")).toHaveValue("2021-12-31");
  await valoresConservados(page, valores);
  await sinResultado(page);
  await revisar(page, info.project.name);
});
