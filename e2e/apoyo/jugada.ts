import type { Page } from "@playwright/test";

/** [001] RN-05 (enmienda del 22/12/2026): marca algunas modalidades en Registrar una jugada. */
export async function elegirModalidades(page: Page, nombres = ["TRADICIONAL", "LA SEGUNDA"]) {
  for (const name of nombres) await page.getByRole("checkbox", { name, exact: true }).check();
}
