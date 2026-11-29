// [004] HU-02 (quickstart §§ 4.1 a 4.6): revisar y publicar lo cargado. El 3426 está publicado a
// mano (preparar_e2e) con otro pozo de Revancha que el de sorteo-3426.csv. El recorrido completo
// cambia los datos, así que corre una vez (escritorio); a 360 px se verifica la misma página.
import { expect, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { archivoCarga, RUTAS_004 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";
import { procesarCargas } from "../apoyo/trabajador";

const PANEL = "/administracion/concursos/3426/";
const PUBLICAR = "/administracion/concursos/3426/revancha/premios/publicar/";

test("cargar sobre un sorteo publicado, revisar el origen y publicar (AC-2.1 a AC-2.6)", async ({ page, browser }, info) => {
  test.skip(info.project.name !== "escritorio", "Cambia los datos: una sola vez");
  test.setTimeout(120_000);
  const visitante = await browser.newPage();
  await visitante.goto("/resultados/3426/");
  await expect(visitante.getByText("$ 1.400.000.000,00").first()).toBeVisible();

  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await page.getByLabel(msg("carga.archivos")).setInputFiles(archivoCarga(info, "sorteo-3426.csv"));
  await page.getByRole("button", { name: msg("carga.revisar") }).click();
  await page.waitForURL(/\/administracion\/cargas\/\d+\/$/);
  await expect(page.getByText(msg("carga.col_reemplazar"))).toBeVisible();
  await page.getByRole("button", { name: msg("carga.confirmar") }).click();
  procesarCargas(info);

  // AC-2.1: el visitante sigue viendo lo publicado.
  await visitante.reload();
  await expect(visitante.getByText("$ 1.400.000.000,00").first()).toBeVisible();

  // AC-2.2, AC-2.3: origen y comparación lado a lado con "Cambia".
  await page.goto(PANEL);
  const origen = page.locator("[data-panel-origen]").first();
  await origen.locator("summary").click();
  await expect(origen.getByText("sorteo-3426.csv").first()).toBeVisible();
  await page.goto(PUBLICAR);
  const comparacion = page.locator("table.comparacion-valores");
  await expect(comparacion.getByText(msg("carga.origen_cambia"))).toBeVisible();
  await expect(comparacion.getByText("$ 1.450.000.000,00")).toBeVisible();
  await sinIncidenciasGraves(page);
  await page.setViewportSize({ width: 360, height: 740 });
  await sinDesplazamientoHorizontal(page);
  await page.setViewportSize({ width: 1280, height: 800 });

  // AC-2.6: publicar; el visitante ve el importe nuevo con "Corregido el".
  const confirmar = page.getByLabel("Revisé las advertencias y confirmo que la información es correcta");
  if (await confirmar.count()) await confirmar.check();
  await page.getByLabel("Confirmo que cotejé esta información con la fuente oficial").check();
  await page.getByRole("button", { name: /Publicar/ }).click();
  await page.waitForURL(PANEL);
  await visitante.reload();
  await expect(visitante.getByText("$ 1.450.000.000,00").first()).toBeVisible();
  await expect(visitante.getByText(/Corregido el/).first()).toBeVisible();
  await visitante.close();
});

test("el panel de un sorteo cargado se recorre sin scripts y a 360 px (AC-2.2, NFR-003)", async ({ page }, info) => {
  test.skip(!["sin-scripts", "movil"].includes(info.project.name), "Complemento del recorrido");
  await ingresarComo(page, "admin", PANEL);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await sinDesplazamientoHorizontal(page);
});
