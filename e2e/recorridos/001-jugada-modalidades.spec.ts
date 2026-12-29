// [001] AC-4.18 a AC-4.20 (enmienda del 22/12/2026): Registrar una jugada con una o varias
// modalidades, los números solo en la grilla y sin costo. Con y sin scripts.
import { expect, test } from "@playwright/test";
import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { elegirModalidades } from "../apoyo/jugada";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";

const NUEVA = "/mis-jugadas/nueva/";

test("el formulario tiene sorteo, modalidades y grilla; ni campo de texto ni costo", async ({ page }, info) => {
  await ingresarComo(page, "usuaria", NUEVA);
  const formulario = page.locator("#form-jugada");
  await expect(formulario.getByRole("group", { name: msg("jugada.campo_modalidades") }).getByRole("checkbox")).toHaveCount(5);
  await expect(formulario.getByRole("textbox")).toHaveCount(0);
  await expect(formulario.getByText(msg("rot.costo"))).toHaveCount(0);
  await sinDesplazamientoHorizontal(page);
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
});

test("sin modalidades o con POZO EXTRA solo, muestra el error y conserva lo elegido", async ({ page }) => {
  await ingresarComo(page, "usuaria", NUEVA);
  await page.getByLabel("Sorteo", { exact: true }).selectOption({ index: 1 });
  await page.getByRole("button", { name: msg("rot.registrar_jugada_boton") }).click();
  await expect(page.locator("#modalidades_error")).toHaveText(msg("jugada.falta_modalidad"));
  await elegirModalidades(page, ["POZO EXTRA"]);
  await page.getByRole("button", { name: msg("rot.registrar_jugada_boton") }).click();
  await expect(page.locator("#modalidades_error")).toHaveText(msg("admin.premio_extra_requiere"));
  await expect(page.getByRole("checkbox", { name: "POZO EXTRA" })).toBeChecked();
  await expect(page.getByLabel("Sorteo", { exact: true })).not.toHaveValue("");
});

test("registra la jugada solo en las modalidades elegidas", async ({ page }) => {
  await ingresarComo(page, "usuaria", NUEVA);
  await page.getByLabel("Sorteo", { exact: true }).selectOption({ index: 1 });
  await elegirModalidades(page);
  const elegidos = new Set<string>();
  while (elegidos.size < 6) elegidos.add(String(Math.floor(Math.random() * 46)).padStart(2, "0"));
  for (const n of elegidos) await page.locator("label", { has: page.locator(`input[name=numeros][value="${n}"]`) }).click();
  await page.getByRole("button", { name: msg("rot.registrar_jugada_boton") }).click();
  await page.waitForURL(/\/mis-jugadas\/$/);
  const texto = msg("rot.participa_en", { modalidades: "TRADICIONAL, LA SEGUNDA" });
  await expect(page.locator("tbody tr").getByText(texto, { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("columnheader", { name: msg("rot.costo") })).toHaveCount(0);
});
