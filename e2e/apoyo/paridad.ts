// [005] SC-007, NFR-001, T010: las dos interfaces muestran el mismo título, los mismos encabezados y
// los mismos botones en cada estado de pantalla (el método de la auditoría § 2, incorporado a e2e/).
//
// Solo actúa en convivencia (E2E_CONVIVENCIA=1, E2E_BASE_URL = el enrutador): contra Django directo
// no hay nada que comparar. E2E_DJANGO_URL es Django sin el enrutador, en el mismo host que Caddy
// para compartir la cookie de sesión (por omisión http://localhost:8000).
import { expect, type Page } from "@playwright/test";

import { CONVIVENCIA } from "./convivencia";

export const DJANGO_URL = process.env.E2E_DJANGO_URL ?? "http://localhost:8000";

export type Firma = { h1: string | null; encabezados: string[]; botones: string[] };

/** Título, encabezados (h1 a h3) y nombres accesibles de los botones visibles con `data-variante`. */
export async function firmaPantalla(page: Page): Promise<Firma> {
  return page.evaluate(() => {
    const visible = (e: Element) => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== "hidden";
    };
    const texto = (e: Element) => (e.textContent ?? "").replace(/\s+/g, " ").trim();
    const h1 = document.querySelector("main h1");
    return {
      h1: h1 ? texto(h1) : null,
      encabezados: Array.from(document.querySelectorAll("main h1, main h2, main h3")).filter(visible).map(texto),
      botones: Array.from(document.querySelectorAll("main [data-variante]"))
        .filter(visible)
        .map((e) => e.getAttribute("aria-label") ?? texto(e)),
    };
  });
}

/**
 * Abre `ruta` en Django directo, en una página nueva del mismo contexto (misma sesión), y compara
 * su firma con la de `page` (la interfaz detrás del enrutador). Sin convivencia, no hace nada.
 */
export async function compararConDjango(page: Page, ruta: string) {
  if (!CONVIVENCIA) return;
  const nueva = await firmaPantalla(page);
  const django = await page.context().newPage();
  try {
    await django.goto(new URL(ruta, DJANGO_URL).toString());
    const actual = await firmaPantalla(django);
    expect(nueva, `Misma firma de pantalla en las dos interfaces: ${ruta}`).toEqual(actual);
  } finally {
    await django.close();
  }
}
