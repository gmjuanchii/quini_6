// [005] R-18, T001: guion de capturas de solo lectura (línea base de cada etapa, SC-007, AC-8.3).
// Mismo servidor y mismas opciones que playwright.config.ts; solo corre recorridos/capturas.spec.ts
// (`npm run capturas -w e2e`). `npm run e2e` no lo ejecuta (testIgnore en la configuración común).
import { defineConfig } from "@playwright/test";

import comun from "./playwright.config";

export default defineConfig({
  ...comun,
  testMatch: "capturas.spec.ts",
  testIgnore: [],
  projects: [{ name: "capturas" }],
  timeout: 30 * 60_000,
  reporter: [["list"]],
});
