// [006] HU-01 (T018, quickstart § 3.A): simular una combinación sin cuenta y ver el resumen, el
// listado de premios y la leyenda (AC-1.1 a AC-1.10), con la composición de ui/patrones.md § 5.6.
// Contra Django y, detrás de Caddy (E2E_RUTAS_NEXT=/simulacion*), contra Next.js. Solo consulta.
//
// Desde [006] T031 (RN-11) también dan premios los sorteos anteriores al 18/06/2024 (los de 2015
// del escenario), así que los valores fijos salen solo de la serie de febrero de 2025
// (DATOS_006.serie, con período en la dirección); sin período, el guion lee los totales en la página
// en lugar de fijarlos, porque dependen de todo el escenario.
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import {
  COMBINACION_CON_PREMIOS,
  COMBINACION_SIN_PREMIOS,
  DATOS_006,
  prepararDatos,
} from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";
import { ingresarComo } from "../apoyo/sesion";

const RUTA = "/simulacion/";
/** AC-1.3: orden de las modalidades dentro de un sorteo (nombres vigentes, dato de la API). */
const ORDEN_MODALIDADES = ["TRADICIONAL", "LA SEGUNDA", "REVANCHA", "SIEMPRE SALE", "POZO EXTRA"];
const COLUMNA = { sorteo: 0, fecha: 1, modalidad: 2, aciertos: 3, categoria: 4, importe: 5 } as const;

const dosDigitos = (n: number) => String(n).padStart(2, "0");
const fechaAr = (iso: string) => iso.split("-").reverse().join("/");
const escapar = (texto: string) => texto.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** Dirección de una consulta, como la arma el formulario (n1…n6 y, opcional, el período). */
function consulta(combinacion: readonly number[], periodo?: { desde: string; hasta: string }) {
  const parametros = new URLSearchParams(combinacion.map((n, i) => [`n${i + 1}`, dosDigitos(n)]));
  if (periodo) {
    parametros.set("desde", periodo.desde);
    parametros.set("hasta", periodo.hasta);
  }
  return `${RUTA}?${parametros}`;
}

const navegacion = (page: Page) => page.getByRole("navigation", { name: msg("nav.principal") });
const campo = (page: Page, n: number) => page.getByLabel(msg("sim.numero_n", { n }));
const resumen = (page: Page) => page.getByRole("heading", { level: 2, name: msg("sim.resumen") });
const tituloPremios = (page: Page) =>
  page.getByRole("heading", { level: 2, name: msg("sim.titulo_premios"), exact: true });
const tabla = (page: Page) => page.locator("main").getByRole("table");
const filas = (page: Page) => tabla(page).locator("tbody tr");
const vacio = (page: Page) => page.locator('main [data-estado-vacio="sin_resultados"]');

/** Valor (`dd`) de un dato del resumen (`ListaDatos`), por su rótulo exacto. */
function dato(page: Page, rotulo: string) {
  return page
    .locator("main [data-lista-datos] dt")
    .filter({ hasText: new RegExp(`^\\s*${escapar(rotulo)}\\s*$`) })
    .locator("xpath=following-sibling::dd[1]");
}

/** Elige una sección en la navegación principal; a 360 px, con scripts, primero abre "Menú". */
async function irA(page: Page, nombre: string) {
  if (!(await navegacion(page).isVisible())) {
    await page.getByRole("button", { name: msg("nav.menu") }).click();
  }
  await navegacion(page).getByRole("link", { name: nombre, exact: true }).click();
}

/** Completa los seis números y pulsa "Simular" (sin período: el formulario de HU-01 no lo tiene). */
async function simular(page: Page, combinacion: readonly number[]) {
  for (const [i, n] of combinacion.entries()) await campo(page, i + 1).fill(dosDigitos(n));
  await page.getByRole("button", { name: msg("sim.simular") }).click();
  await page.waitForURL((url) => url.pathname === RUTA && url.searchParams.has("n1"));
}

async function revisar(page: Page, proyecto: string) {
  if (proyecto !== "sin-scripts") await sinIncidenciasGraves(page); // axe necesita scripts
  await sinDesplazamientoHorizontal(page);
}

/** AC-1.10: solo el formulario vacío y la leyenda, sin resumen, listado ni errores. */
async function formularioVacio(page: Page) {
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(msg("sim.titulo"));
  await expect(page.getByText(msg("sim.leyenda"))).toBeVisible();
  await expect(page.getByRole("group", { name: msg("sim.combinacion") })).toBeVisible();
  for (let n = 1; n <= 6; n++) await expect(campo(page, n)).toHaveValue("");
  await expect(page.getByRole("button", { name: msg("sim.simular") })).toBeVisible();
  await expect(resumen(page)).toHaveCount(0);
  await expect(tituloPremios(page)).toHaveCount(0);
  await expect(tabla(page)).toHaveCount(0);
  await expect(page.locator("main").getByRole("alert")).toHaveCount(0);
}

/** Texto del resultado (resumen y listado), para comparar dos perfiles (AC-1.8). */
async function textoDelResultado(page: Page) {
  await expect(resumen(page)).toBeVisible();
  const datos = await page.locator("main [data-lista-datos]").innerText();
  const listado = (await tabla(page).count()) ? await tabla(page).innerText() : "";
  return `${datos}\n${listado}`;
}

/** "Mis jugadas": el total de la barra y las filas visibles ("" con el estado vacío). */
async function jugadasRegistradas(page: Page) {
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(msg("rot.mis_jugadas"));
  const barra = page.locator("main [data-barra-resultados]").getByRole("status");
  const total = (await barra.count()) ? (await barra.innerText()).trim() : "";
  return `${total} · ${await page.locator("main tbody tr").count()}`;
}

test("sin sesión, 'Simulación' muestra el formulario vacío y la leyenda (AC-1.1, AC-1.6, AC-1.10)", async ({
  page,
}, info) => {
  await page.goto("/");
  await irA(page, msg("nav.simulacion"));
  await expect(page).toHaveURL(new RegExp(`${escapar(RUTA)}$`)); // no pide ingresar (AC-1.1)
  await formularioVacio(page);
  if (await navegacion(page).isVisible()) {
    await expect(navegacion(page).getByRole("link", { name: msg("nav.simulacion"), exact: true })).toHaveAttribute(
      "aria-current",
      "page",
    );
  }
  expect(await principalesVisibles(page), "'Simular' es el único principal").toBe(1);
  await revisar(page, info.project.name);
});

test("simular una combinación con premios: resumen, listado del más reciente al más antiguo y sin totales (AC-1.1, AC-1.3, AC-1.4, AC-1.6)", async ({
  page,
}, info) => {
  await page.goto("/");
  await irA(page, msg("nav.simulacion"));
  await simular(page, COMBINACION_CON_PREMIOS);
  await expect(page).not.toHaveURL(/\/ingresar\//);

  // Cada campo conserva lo ingresado (FR-002) y la leyenda acompaña el resultado (AC-1.6).
  for (const [i, n] of COMBINACION_CON_PREMIOS.entries()) await expect(campo(page, i + 1)).toHaveValue(dosDigitos(n));
  await expect(page.getByText(msg("sim.leyenda"))).toBeVisible();

  // Resumen: combinación ordenada, período del histórico, sorteos considerados y premios.
  await expect(resumen(page)).toBeVisible();
  const ordenada = [...COMBINACION_CON_PREMIOS].sort((a, b) => a - b).map(dosDigitos);
  await expect(dato(page, msg("sim.dato_combinacion"))).toContainText(new RegExp(ordenada.join("[\\s\\S]*")));
  const fecha = "\\d{2}/\\d{2}/\\d{4}";
  const periodo = escapar(msg("sim.periodo_del_al", { desde: "DESDE", hasta: "HASTA" }))
    .replace("DESDE", fecha)
    .replace("HASTA", fecha);
  await expect(dato(page, msg("sim.dato_periodo"))).toHaveText(new RegExp(`^${periodo}$`));
  const sorteos = Number((await dato(page, msg("sim.dato_sorteos")).innerText()).replace(/\D/g, ""));
  expect(sorteos, "Sorteos considerados").toBeGreaterThanOrEqual(12);
  const premios = dato(page, msg("sim.dato_premios"));
  const total = Number(((await premios.innerText()).match(/\d[\d.]*/) ?? ["0"])[0].replace(/\./g, ""));
  expect(total, "Premios de la serie de febrero de 2025 como mínimo").toBeGreaterThanOrEqual(
    DATOS_006.serie.premios,
  );
  for (const modalidad of ["TRADICIONAL", "LA SEGUNDA"]) {
    await expect(premios).toContainText(new RegExp(`${escapar(modalidad)}: \\d+`));
  }

  // Listado: primera página (de a 20), del sorteo más reciente al más antiguo y, en un sorteo, por
  // modalidad (AC-1.3).
  await expect(tituloPremios(page)).toBeVisible();
  await expect(filas(page)).toHaveCount(Math.min(total, 20));
  const renglones = await filas(page).evaluateAll((trs) =>
    trs.map((tr) => Array.from(tr.querySelectorAll("td"), (td) => (td.textContent ?? "").trim())),
  );
  const clave = (r: string[]) => {
    const [dia, mes, anio] = (r[COLUMNA.fecha].match(/\d{2}\/\d{2}\/\d{4}/) ?? [""])[0].split("/");
    return { fecha: `${anio}-${mes}-${dia}`, sorteo: Number((r[COLUMNA.sorteo].match(/\d+/) ?? ["0"])[0]) };
  };
  for (let i = 1; i < renglones.length; i++) {
    const antes = clave(renglones[i - 1]);
    const ahora = clave(renglones[i]);
    expect(ahora.fecha <= antes.fecha, `renglón ${i + 1}: fecha no posterior a la anterior`).toBe(true);
    if (ahora.sorteo === antes.sorteo) {
      const orden = (r: string[]) => ORDEN_MODALIDADES.findIndex((m) => r[COLUMNA.modalidad].includes(m));
      expect(orden(renglones[i]), `renglón ${i + 1}: orden de modalidades`).toBeGreaterThan(orden(renglones[i - 1]));
    }
  }

  // AC-1.4: ningún total ni suma de importes.
  await expect(page.locator("main")).not.toContainText(/\btotal/i);
  await revisar(page, info.project.name);
});

test("cada renglón muestra el premio y el número lleva al detalle público del sorteo (AC-1.2, AC-1.3)", async ({
  page,
}, info) => {
  await page.goto(consulta(COMBINACION_CON_PREMIOS, DATOS_006.serie));
  const { desde, hasta, premios } = DATOS_006.serie;
  await expect(dato(page, msg("sim.dato_periodo"))).toHaveText(
    msg("sim.periodo_del_al", { desde: fechaAr(desde), hasta: fechaAr(hasta) }),
  );
  // Tercer Premio en TRADICIONAL y en LA SEGUNDA de cada sorteo de la serie (datos.ts).
  const porModalidad = premios / 2;
  const resumenPremios = dato(page, msg("sim.dato_premios"));
  await expect(resumenPremios).toContainText(new RegExp(`^\\s*${premios}\\b`));
  await expect(resumenPremios).toContainText(msg("sim.premios_modalidad", { modalidad: "TRADICIONAL", n: porModalidad }));
  await expect(resumenPremios).toContainText(msg("sim.premios_modalidad", { modalidad: "LA SEGUNDA", n: porModalidad }));
  await expect(filas(page)).toHaveCount(20);

  // El sorteo más reciente de la serie: dos renglones, primero TRADICIONAL y después LA SEGUNDA.
  const [primero, segundo] = [filas(page).nth(0), filas(page).nth(1)];
  const enlace = primero.locator("td").nth(COLUMNA.sorteo).getByRole("link");
  const numero = Number(((await enlace.innerText()).match(/\d+/) ?? ["0"])[0]);
  await expect(enlace).toHaveText(new RegExp(`^${escapar(msg("rot.numero_sorteo", { numero }))}`));
  await expect(segundo.locator("td").nth(COLUMNA.sorteo)).toContainText(msg("rot.numero_sorteo", { numero }));
  for (const [fila, modalidad] of [
    [primero, "TRADICIONAL"],
    [segundo, "LA SEGUNDA"],
  ] as const) {
    const celdas = fila.locator("td");
    await expect(celdas.nth(COLUMNA.fecha)).toHaveText(/^\d{2}\/\d{2}\/2025$/);
    await expect(celdas.nth(COLUMNA.modalidad)).toHaveText(modalidad);
    await expect(celdas.nth(COLUMNA.modalidad)).toHaveAttribute("translate", "no");
    await expect(celdas.nth(COLUMNA.aciertos)).toHaveText(msg("rot.n_aciertos", { n: 4 }));
    await expect(celdas.nth(COLUMNA.categoria)).toContainText("Tercer Premio");
    await expect(celdas.nth(COLUMNA.importe)).toHaveText(/^\$ \d{1,3}(\.\d{3})*,\d{2}$/);
  }
  await revisar(page, info.project.name);

  // 16/12/2026: el detalle recibe la consulta en ?volver= y "← Simulación" vuelve a "Premios".
  const direccion = page.url();
  await enlace.click();
  await expect(page).toHaveURL(new RegExp(`/resultados/${numero}/\\?volver=%2Fsimulacion%2F%3F`));
  const volver = page.locator("main a[data-volver]");
  await expect(volver).toHaveText(msg("nav.simulacion"));
  await volver.click();
  await expect(page).toHaveURL(`${direccion}#premios`);
});

test("una combinación sin premios muestra el mensaje con los sorteos considerados (AC-1.5)", async ({
  page,
}, info) => {
  await page.goto(RUTA);
  await simular(page, COMBINACION_SIN_PREMIOS);
  await expect(resumen(page)).toBeVisible();
  const sorteos = (await dato(page, msg("sim.dato_sorteos")).innerText()).trim();
  expect(Number(sorteos.replace(/\D/g, "")), "Sorteos considerados").toBeGreaterThan(1);
  await expect(vacio(page).getByRole("heading", { level: 3 })).toHaveText(msg("sim.sin_premios", { n: sorteos }));
  await expect(vacio(page).getByRole("link")).toHaveCount(0); // sin acción
  await expect(tabla(page)).toHaveCount(0);
  // Sin aciertos ni "mejor coincidencia" (RN-03).
  await expect(page.locator("main")).not.toContainText(/aciert/i);
  await expect(page.getByText(msg("sim.leyenda"))).toBeVisible();
  await revisar(page, info.project.name);
});

test("con sesión, simular no registra jugadas y 'Simulación' vuelve vacía (AC-1.7)", async ({ page }, info) => {
  await ingresarComo(page, DATOS_006.jugada2015.perfil, "/mis-jugadas/");
  const antes = await jugadasRegistradas(page);
  await irA(page, msg("nav.simulacion"));
  await formularioVacio(page);
  await simular(page, COMBINACION_CON_PREMIOS);
  await expect(resumen(page)).toBeVisible();
  await irA(page, msg("nav.mis_jugadas"));
  expect(await jugadasRegistradas(page), "Ninguna jugada nueva (RN-09, SC-008)").toBe(antes);
  // El formulario no recuerda la combinación si no está en la dirección.
  await irA(page, msg("nav.simulacion"));
  await expect(page).toHaveURL(new RegExp(`${escapar(RUTA)}$`));
  await formularioVacio(page);
  await revisar(page, info.project.name);
});

test("un administrador ve el mismo resultado que un visitante (AC-1.8)", async ({ page }) => {
  const direccion = consulta(COMBINACION_CON_PREMIOS, DATOS_006.serie);
  await page.goto(direccion);
  const visitante = await textoDelResultado(page);
  await ingresarComo(page, "admin", direccion);
  await expect(page).toHaveURL(new RegExp(`${escapar(RUTA)}\\?`));
  expect(await textoDelResultado(page)).toBe(visitante);
});

test.describe("sin sorteos publicados", () => {
  test.describe.configure({ mode: "serial" });
  test.beforeAll(async ({}, info) => prepararDatos(info.config, { vacio: true }));
  test.afterAll(async ({}, info) => prepararDatos(info.config));

  test("se ve el mensaje de ausencia de información y ningún listado (AC-1.9)", async ({ page }, info) => {
    await page.goto(RUTA);
    await simular(page, COMBINACION_CON_PREMIOS);
    await expect(resumen(page)).toBeVisible();
    await expect(dato(page, msg("sim.dato_sorteos"))).toHaveText(/^\s*0\s*$/);
    await expect(vacio(page).getByRole("heading", { level: 3 })).toHaveText(msg("sim.sin_informacion"));
    await expect(tabla(page)).toHaveCount(0);
    await revisar(page, info.project.name);
  });
});
