// [005] HU-08 (T131, quickstart § 4): toda pantalla de Administración con ruta, "Volver" al nivel
// anterior con su nombre y h1 = último nivel; límites de la carga en "MB". Django y (detrás de
// Caddy) Next.js. No cambia ningún sorteo.
import { expect, type Page, test } from "@playwright/test";

import { SORTEOS_AMPLIACION } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";

/** AC-8.1: el h1 coincide con el último nivel de la ruta. */
async function tituloEsUltimoNivel(page: Page) {
  const ruta = page.locator("main [data-encabezado-pagina] nav ol li");
  const ultimo = (await ruta.last().innerText()).trim();
  await expect(page.locator("main h1")).toHaveText(ultimo);
}

async function volver(page: Page, esperado: RegExp) {
  await page.locator("main [data-volver]").click();
  await expect(page).toHaveURL(esperado);
}

test("Administración → Administrar sorteos → un sorteo → Modificar sorteo, y de vuelta", async ({ page }) => {
  await ingresarComo(page, "admin");
  const n = SORTEOS_AMPLIACION.listo;
  await page.goto("/administracion/");
  await page.getByRole("link", { name: msg("adm.opcion_sorteos"), exact: true }).first().click();
  await tituloEsUltimoNivel(page);
  await page.goto(`/administracion/concursos/${n}/`);
  await tituloEsUltimoNivel(page);
  await page.getByRole("link", { name: msg("rot.adm_modificar_sorteo") }).click();
  await tituloEsUltimoNivel(page);
  await expect(page.locator("main [data-volver]")).toHaveText(msg("rot.sorteo_numero", { numero: n }));
  await volver(page, new RegExp(`/administracion/concursos/${n}/$`));
  await volver(page, /\/administracion\/concursos\/(\?.*)?$/);
  await volver(page, /\/administracion\/$/);
  await sinDesplazamientoHorizontal(page);
});

test("Administración → Administrar permisos → Quitar permiso, y de vuelta", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/permisos/");
  await tituloEsUltimoNivel(page);
  const quitar = page.locator('main a[href$="/quitar/"]').first();
  test.skip((await quitar.count()) === 0, "Sin otra cuenta administradora para quitar");
  await page.goto((await quitar.getAttribute("href"))!);
  await expect(page.locator("main [data-volver]")).toHaveText(msg("permisos.titulo"));
  await volver(page, /\/administracion\/permisos\/$/);
  await volver(page, /\/administracion\/$/);
});

test("AC-8.5: los límites de la carga se expresan en MB", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/cargas/");
  await expect(page.locator("main")).toContainText(msg("carga.archivos_ayuda"));
});

// AC-8.3: alto del bloque ruta + "Volver" + título a 360 px antes de [005] (linea-base.md), en las
// pantallas que ya mostraban las tres cosas y conservan el título. (En el resto no había "Volver".)
const ALTO_ANTERIOR: [string, number][] = [
  [`/administracion/concursos/${SORTEOS_AMPLIACION.listo}/`, 160],
  [`/administracion/concursos/${SORTEOS_AMPLIACION.listo}/eliminar/`, 176],
  ["/administracion/concursos/nuevo/", 160],
];

test("AC-8.3: a 360 px la ruta, \"Volver\" y el título ocupan menos alto que antes", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await ingresarComo(page, "admin");
  for (const [ruta, antes] of ALTO_ANTERIOR) {
    await page.goto(ruta);
    const nav = page.locator("main .ruta-navegacion");
    await expect(nav).toBeVisible();
    await expect(page.locator("main [data-volver]")).toBeVisible();
    const arriba = (await nav.boundingBox())!;
    const titulo = (await page.locator("main h1").boundingBox())!;
    expect(titulo.y + titulo.height - arriba.y, ruta).toBeLessThan(antes);
  }
});

test("AC-8.5: un archivo de 5.000.000 bytes no se rechaza por tamaño", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/cargas/");
  // Una sola línea sin datos: se revisa y se informa por su contenido, nunca por su tamaño.
  await page.getByLabel(msg("carga.archivos")).setInputFiles({
    name: "cinco-megas.csv",
    mimeType: "text/csv",
    buffer: Buffer.alloc(5_000_000, "a"),
  });
  await page.getByRole("button", { name: msg("carga.revisar") }).click();
  await page.waitForURL(/\/administracion\/cargas\/\d+\/$/);
  await expect(page.locator("main")).toContainText(msg("carga.motivo_vacio"));
});
