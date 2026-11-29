// [004] HU-05 (quickstart §§ 4.7 a 4.9): de dónde viene cada dato cargado. Dos cargas sucesivas del
// 3426 con valores distintos (sorteo-3426-b.csv y sorteo-3426.csv), publicadas; el historial muestra
// cada archivo y qué versión sustituyó a cuál; la marca "Calculado" solo para el administrador; la
// lista de cargas, el resumen y la descarga con el nombre original (siempre la atiende Django).
import { expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { archivoCarga, RUTAS_004 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";
import { procesarCargas } from "../apoyo/trabajador";

const HISTORIAL = "/administracion/concursos/3426/historial/";
const PUBLICAR = "/administracion/concursos/3426/revancha/premios/publicar/";

async function cargarArchivo(page: Page, info: TestInfo, nombre: string) {
  await page.goto(RUTAS_004.cargas);
  await page.getByLabel(msg("carga.archivos")).setInputFiles(archivoCarga(info, nombre));
  await page.getByRole("button", { name: msg("carga.revisar") }).click();
  await page.waitForURL(/\/administracion\/cargas\/\d+\/$/);
  await page.getByRole("button", { name: msg("carga.confirmar") }).click();
  procesarCargas(info);
}

async function publicarRevancha(page: Page) {
  await page.goto(PUBLICAR);
  if (!(await page.getByRole("button", { name: /Publicar/ }).count())) return; // nada en Borrador
  const confirmar = page.getByLabel("Revisé las advertencias y confirmo que la información es correcta");
  if (await confirmar.count()) await confirmar.check();
  await page.getByLabel("Confirmo que cotejé esta información con la fuente oficial").check();
  await page.getByRole("button", { name: /Publicar/ }).click();
}

test("historial con cada archivo, calculados y descarga (AC-5.1 a AC-5.4)", async ({ page, browser }, info) => {
  test.skip(info.project.name !== "escritorio", "Cambia los datos: una sola vez");
  test.setTimeout(180_000);
  await ingresarComo(page, "admin", RUTAS_004.cargas);

  // AC-5.1, AC-5.2: dos cargas sucesivas y su publicación.
  await cargarArchivo(page, info, "sorteo-3426-b.csv");
  await publicarRevancha(page);
  await cargarArchivo(page, info, "sorteo-3426.csv");
  await publicarRevancha(page);
  await page.goto(HISTORIAL);
  const origenes = page.locator("[data-origen-cambio]");
  await expect(origenes.filter({ hasText: "sorteo-3426-b.csv" }).first()).toBeVisible();
  await expect(origenes.filter({ hasText: "sorteo-3426.csv" }).first()).toBeVisible();
  await expect(page.getByText(msg("admin.accion_cargar_archivo")).first()).toBeVisible();
  await expect(page.getByText("Publicar corrección").first()).toBeVisible();
  await sinIncidenciasGraves(page);

  // AC-5.3: "Calculado: …" para el administrador; el visitante ve el valor sin marca.
  await cargarArchivo(page, info, "valido-3.0.csv");
  await page.goto("/administracion/concursos/3420/");
  const origen = page.locator("[data-panel-origen]").first();
  await origen.locator("summary").click();
  await expect(page.getByText(msg("carga.marca_calculado", { calculo: "importe individual × ganadores" })).first()).toBeAttached();
  const visitante = await browser.newPage();
  await visitante.goto("/resultados/3426/");
  await expect(visitante.getByText(/Calculado/)).toHaveCount(0);
  await visitante.close();

  // AC-5.4: lista de cargas, resumen y descarga con su nombre original.
  await page.goto(RUTAS_004.cargas);
  const anteriores = page.locator("section").filter({ has: page.getByRole("heading", { name: msg("carga.anteriores") }) });
  await expect(anteriores.getByText("valido-3.0.csv").first()).toBeVisible();
  await anteriores.getByRole("link").first().click();
  await page.waitForURL(/\/administracion\/cargas\/\d+\/$/);
  const descarga = page.getByRole("link", { name: msg("carga.descargar", { nombre: "valido-3.0.csv" }) });
  const href = await descarga.getAttribute("href");
  const respuesta = await page.request.get(href!);
  expect(respuesta.status()).toBe(200);
  expect(respuesta.headers()["content-disposition"]).toContain('filename="valido-3.0.csv"');
  expect(respuesta.headers()["x-content-type-options"]).toBe("nosniff");
  const quien = respuesta.headers()["x-interfaz"] ?? null;
  if (quien) expect(quien).toBe("django"); // detrás del enrutador, siempre Django
});

test("las cargas anteriores se ven sin scripts y a 360 px (NFR-002, NFR-003)", async ({ page }, info) => {
  test.skip(!["sin-scripts", "movil"].includes(info.project.name), "Complemento del recorrido");
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await expect(page.getByRole("heading", { name: msg("carga.anteriores") })).toBeVisible();
  await sinDesplazamientoHorizontal(page);
});
