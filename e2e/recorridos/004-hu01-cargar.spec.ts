// [004] HU-01 (quickstart §§ 3.1 a 3.12): cargar sorteos desde uno o varios archivos CSV, con y sin
// scripts, contra Django y (detrás de Caddy) contra Next.js. El trabajador corre una vuelta con
// procesarCargas() después de confirmar.
import { expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { archivoCarga, RUTAS_004 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";
import { procesarCargas } from "../apoyo/trabajador";

const LOTE = ["valido-3.0.csv", "parcial-3.0.csv", "encabezado-roto.csv"];

test.describe.configure({ mode: "serial" });

/** axe se ejecuta dentro de la página: sin scripts no corre (como en los guiones de [003]). */
export async function accesible(page: Page, info: TestInfo) {
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
}

test("revisar, confirmar y ver el resumen final (AC-1.1 a AC-1.4, AC-1.8, AC-1.13)", async ({ page }, info) => {
  test.setTimeout(120_000);
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await expect(page.getByRole("heading", { level: 1, name: msg("carga.titulo") })).toBeVisible();
  await expect(page.getByRole("navigation", { name: msg("nav.ruta") })).toBeVisible();
  const campo = page.getByLabel(msg("carga.archivos"));
  await campo.setInputFiles(LOTE.map((n) => archivoCarga(info, n)));
  if (info.project.name !== "sin-scripts") {
    // AC-1.1: con scripts, los nombres elegidos antes de enviar.
    const elegidos = page.locator("[data-archivos-elegidos]");
    await expect(elegidos.getByText(msg("carga.elegidos"))).toBeVisible();
    for (const nombre of LOTE) await expect(elegidos.getByText(nombre, { exact: false })).toBeVisible();
  }
  await accesible(page, info);
  const revisar = page.getByRole("button", { name: msg("carga.revisar") });
  await revisar.click();
  await page.waitForURL(/\/administracion\/cargas\/\d+\/$/);

  // AC-1.2, AC-1.8, AC-1.13: revisión previa por archivo; nada guardado todavía.
  await expect(page.getByText(msg("carga.sin_guardar"))).toBeVisible();
  for (const nombre of LOTE) await expect(page.getByRole("heading", { level: 3, name: nombre })).toBeVisible();
  await expect(page.getByText("Fila 12: el valor 47 de numero_3 no es un número del 00 al 45").first()).toBeVisible();
  await expect(page.getByText(msg("carga.motivo_encabezado")).first()).toBeVisible();
  await accesible(page, info);

  // AC-1.3: confirmar y, con el trabajador, el resumen final.
  const url = page.url();
  await page.getByRole("button", { name: msg("carga.confirmar") }).click();
  await page.waitForURL(url);
  await expect(page.getByText(/archivos procesados/)).toBeVisible();
  procesarCargas(info);
  await page.reload();
  await expect(page.getByText(msg("carga.avance", { procesados: 3, total: 3 }))).toBeVisible({ timeout: 15_000 });
  const resumen = (nombre: string) => page.locator("[data-resumen-archivo]").filter({ has: page.getByRole("heading", { name: nombre }) });
  await expect(resumen("valido-3.0.csv").getByText(msg("carga.archivo_cargado"), { exact: true })).toBeVisible();
  await expect(resumen("parcial-3.0.csv").getByText(msg("carga.archivo_con_advertencias"))).toBeVisible();
  await expect(resumen("encabezado-roto.csv").getByText(msg("carga.archivo_no_cargado"))).toBeVisible();
  await expect(resumen("encabezado-roto.csv").getByText(msg("carga.motivo_encabezado"))).toBeVisible();
  await accesible(page, info);

  // AC-1.10: al volver atrás no queda ninguna confirmación para repetir. (Django vuelve a la misma
  // dirección; Next.js reemplaza esa entrada del historial y vuelve a la lista.)
  await page.goBack();
  await expect(page).toHaveURL(/\/administracion\/cargas\/(\d+\/)?$/);
  await page.goto(url);
  await expect(page.getByRole("button", { name: msg("carga.confirmar") })).toHaveCount(0);
});

test("el botón muestra el estado de trabajo al hacer clic (NFR-004)", async ({ page }, info) => {
  test.skip(info.project.name === "sin-scripts", "El estado de trabajo lo muestra el script del botón");
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await page.getByLabel(msg("carga.archivos")).setInputFiles(archivoCarga(info, "valido-3.0.csv"));
  const boton = page.getByRole("button", { name: msg("carga.revisar") });
  await Promise.all([page.waitForURL(/\/administracion\/cargas\/\d+\/$/), boton.click()]);
  await expect(page.getByRole("button", { name: msg("carga.confirmar") })).toBeVisible();
});

test("límites del lote (AC-1.11)", async ({ page }, info) => {
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await page.getByLabel(msg("carga.archivos")).setInputFiles(archivoCarga(info, "grande.csv"));
  const texto = msg("carga.archivo_excedido", { nombre: "grande.csv" });
  if (info.project.name !== "sin-scripts") {
    await expect(page.getByText(texto)).toBeVisible(); // validación previa, sin subir nada
  }
  await page.getByRole("button", { name: msg("carga.revisar") }).click();
  await expect(page.getByText(texto)).toBeVisible();
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.cargas}(\\?.*)?$`));
});

test("cargar a mano desde la misma pantalla (AC-1.12)", async ({ page }) => {
  await ingresarComo(page, "admin", RUTAS_004.cargas);
  await page.getByRole("link", { name: msg("carga.manual") }).click();
  await expect(page).toHaveURL(new RegExp(`${RUTAS_004.manual}$`));
});

test("una cuenta común no accede (AC-2.12 de [001])", async ({ page }) => {
  await ingresarComo(page, "usuaria", "/resultados/");
  await page.goto(RUTAS_004.cargas);
  await expect(page.getByText(msg("admin.sin_permiso"))).toBeVisible();
});
