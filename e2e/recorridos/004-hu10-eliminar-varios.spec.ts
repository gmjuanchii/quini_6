// [004] HU-10 (D-25, RN-27): eliminar varios sorteos desde "Administrar sorteos", contra Django y
// (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Crea sus propios sorteos (sin resultados) y los elimina:
// no toca los datos de preparar_e2e.
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";
import { procesarCargas } from "../apoyo/trabajador";

const BASE = "/administracion/concursos";

async function crearSorteo(page: Page, numero: number) {
  await page.goto(`${BASE}/nuevo/`);
  await page.getByLabel("Número de sorteo").fill(String(numero));
  await page.getByRole("textbox", { name: "Fecha del sorteo" }).fill("2025-02-01");
  await page.getByLabel("TRADICIONAL").check();
  await page.getByRole("button", { name: msg("admin.crear") }).click();
  await expect(page).toHaveURL(new RegExp(`${BASE}/${numero}/$`));
}

function barra(page: Page) {
  return page.locator("main [data-barra-resultados]");
}

test("AC-10.1 a AC-10.6: marcar dos sorteos, confirmar y eliminarlos", async ({ page }, info) => {
  test.setTimeout(90_000);
  const primero = 9000 + Math.floor(Math.random() * 900) * 2;
  const numeros = [primero, primero + 1];
  await ingresarComo(page, "admin");
  for (const numero of numeros) await crearSorteo(page, numero);
  const listado = `${BASE}/?numero_desde=${primero}&numero_hasta=${primero + 1}`;

  // AC-10.1: casillas por sorteo y las dos acciones masivas, secundarias.
  await page.goto(listado);
  const seleccionados = barra(page).getByRole("button", { name: msg("listado.eliminar_seleccionados") });
  await expect(seleccionados).toHaveAttribute("data-variante", "secundario");
  await expect(barra(page).getByRole("button", { name: msg("listado.eliminar_n", { n: 2 }) })).toHaveAttribute(
    "data-variante",
    "secundario",
  );
  await seleccionados.click();
  await expect(page.getByText(msg("elim_lote.ninguno_seleccionado")).first()).toBeVisible();

  for (const numero of numeros) await page.getByLabel(msg("listado.seleccionar", { numero })).check();
  await barra(page).getByRole("button", { name: msg("listado.eliminar_seleccionados") }).click();

  // AC-10.2, AC-10.3: confirmación sin cambios todavía, con el efecto a la vista.
  await expect(page).toHaveURL(new RegExp(`${BASE}/eliminaciones/\\d+/$`));
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(msg("elim_lote.titulo"));
  await expect(page.getByText(msg("elim_lote.nada_eliminado"))).toBeVisible();
  await expect(page.getByText(msg("eliminar.irreversible"))).toBeVisible();
  await expect(page.locator("main tr[data-se-elimina]")).toHaveCount(2);
  const confirmar = page.getByRole("button", { name: msg("elim_lote.accion", { n: 2 }) });
  await expect(confirmar).toHaveAttribute("data-variante", "destructivo");
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);

  // AC-10.4 a AC-10.6: en curso, el trabajador los elimina y el resumen da solo la cantidad.
  const direccion = page.url();
  await confirmar.click();
  await expect(page.getByRole("status").filter({ hasText: msg("lote.estado_en_curso") })).toBeVisible();
  procesarCargas(info);
  await page.goto(direccion);
  await expect(page.getByText(msg("elim_lote.terminado", { eliminados: 2, fuera: 0 }))).toBeVisible();
  await expect(page.locator("main tr[data-sorteo]")).toHaveCount(0);

  await page.goto(listado);
  await expect(page.getByText(msg("listado.sin_coincidencias"))).toBeVisible();
});
