// [003] SC-004: auditoría automática con axe; falla ante incidencias críticas o graves.
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

import { sinTransicionEntreDocumentos } from "./sesion";

export async function sinIncidenciasGraves(page: Page) {
  // El análisis es del estado en reposo: sin el puntero sobre una fila o un botón (hover) y sin la
  // transición entre documentos en curso (durante el fundido, axe medía contrastes intermedios).
  await page.mouse.move(0, 0);
  await sinTransicionEntreDocumentos(page);
  // Tampoco la aparición de 200 ms de cada pantalla de Next.js (app/template.tsx).
  await page.evaluate(() =>
    Promise.all(
      document
        .getAnimations()
        .filter((a) => Number.isFinite(a.effect?.getComputedTiming().endTime as number))
        .map((a) => a.finished.catch(() => undefined)),
    ),
  );
  // [005] UX-A11Y-04, R-18: + wcag21a (nombre accesible que contiene el texto visible, WCAG 2.5.3).
  const resultado = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  const graves = resultado.violations.filter((v) => v.impact === "critical" || v.impact === "serious");
  expect(
    graves.map((v) => `${v.id} (${v.impact}): ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`),
    "Incidencias críticas o graves de accesibilidad",
  ).toEqual([]);
}
