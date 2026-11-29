// [004] HU-03 (quickstart §§ 2.1 a 2.7): Administración en dos niveles, con la ruta de navegación,
// con y sin scripts, a 360 px y solo con el teclado, contra Django y (detrás de Caddy) Next.js.
import { expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { RUTAS_004 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";

async function accesible(page: Page, info: TestInfo) {
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
}

test("entrada con dos opciones y Administrar sorteos con dos botones iguales (AC-3.1 a AC-3.4)", async ({ page }, info) => {
  await ingresarComo(page, "admin", "/resultados/");
  const principal = page.getByRole("navigation", { name: "Navegación principal" });
  if (info.project.name !== "movil" || (await page.locator("[data-boton-menu]").isHidden())) {
    await principal.getByRole("link", { name: msg("nav.administracion") }).click();
  } else {
    await page.goto(RUTAS_004.administracion);
  }
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.administracion}$`));
  await expect(page.getByRole("heading", { level: 1, name: msg("adm.titulo") })).toBeVisible();
  const sorteos = page.getByRole("link", { name: msg("adm.opcion_sorteos") });
  const permisos = page.getByRole("link", { name: msg("adm.opcion_permisos") });
  await expect(sorteos).toBeVisible();
  await expect(permisos).toBeVisible();
  await expect(page.getByText(msg("adm.opcion_sorteos_ayuda"))).toBeVisible();
  await accesible(page, info);

  await sorteos.click();
  await expect(page.getByRole("heading", { level: 1, name: msg("admin.titulo_listado") })).toBeVisible();
  await expect(page.getByText("Extracción histórica de sorteos")).toHaveCount(0);
  const extraer = page.getByRole("link", { name: msg("adm.extraer") });
  const cargar = page.getByRole("link", { name: msg("admin.crear"), exact: true });
  const a = (await extraer.boundingBox())!;
  const b = (await cargar.boundingBox())!;
  // Mismo tamaño (AC-3.2); a 360 px quedan apilados y a todo el ancho.
  expect(Math.abs(a.height - b.height)).toBeLessThanOrEqual(1);
  if (info.project.name === "movil") expect(Math.abs(a.width - b.width)).toBeLessThanOrEqual(1);
  expect(await extraer.getAttribute("class")).toBe(await cargar.getAttribute("class"));
  await accesible(page, info);

  await extraer.click();
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.extracciones}$`));
  await page.goBack();
  await page.getByRole("link", { name: msg("admin.crear"), exact: true }).click();
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.cargas}$`));
});

test("la ruta de navegación lleva a cada nivel y se recorre con el teclado (AC-3.5, AC-3.7)", async ({ page }, info) => {
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  const ruta = page.getByRole("navigation", { name: msg("nav.ruta") });
  await expect(ruta.getByRole("listitem")).toHaveCount(3);
  await expect(ruta.locator('[aria-current="page"]')).toHaveText(msg("carga.titulo"));
  if (info.project.name !== "sin-scripts") {
    await ruta.getByRole("link", { name: msg("adm.titulo") }).focus();
    await page.keyboard.press("Tab");
    await expect(ruta.getByRole("link", { name: msg("adm.opcion_sorteos") })).toBeFocused();
    await page.keyboard.press("Enter");
  } else {
    await ruta.getByRole("link", { name: msg("adm.opcion_sorteos") }).click();
  }
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.sorteos}$`));
  await page.getByRole("navigation", { name: msg("nav.ruta") }).getByRole("link", { name: msg("adm.titulo") }).click();
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.administracion}$`));
  await accesible(page, info);
});

test("una cuenta común no ve Administración ni accede (AC-3.6)", async ({ page }) => {
  await ingresarComo(page, "usuaria", "/resultados/");
  await expect(page.getByRole("link", { name: msg("nav.administracion") })).toHaveCount(0);
  for (const ruta of [RUTAS_004.administracion, RUTAS_004.cargas]) {
    await page.goto(ruta);
    await expect(page.getByText(msg("admin.sin_permiso"))).toBeVisible();
  }
});
