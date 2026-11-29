// [004] HU-04 (quickstart §§ 5.1 a 5.7): Administrar permisos. El recorrido completo cambia los
// permisos y los deja como estaban (admin y admin2 administradores, usuaria común); corre una vez
// (escritorio). Con y sin scripts y a 360 px se verifica la pantalla.
import { type Browser, expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { RUTAS_004 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo, type Perfil } from "../apoyo/sesion";

const CORREOS = { admin: "admin@e2e.local", admin2: "admin2@e2e.local", usuaria: "usuaria@e2e.local" };

async function como(browser: Browser, perfil: Perfil, destino = "/resultados/"): Promise<Page> {
  const pagina = await browser.newPage();
  await ingresarComo(pagina, perfil, destino);
  return pagina;
}

async function otorgar(page: Page, correo: string) {
  await page.goto(RUTAS_004.permisos);
  await page.getByLabel(msg("permisos.correo")).fill(correo);
  await page.getByRole("button", { name: msg("permisos.otorgar") }).click();
}

async function quitar(page: Page, correo: string) {
  await page.goto(RUTAS_004.permisos);
  const fila = page.locator(`[data-administrador="${correo}"]`);
  await fila.locator("summary").click();
  await fila.getByRole("menuitem", { name: msg("permisos.quitar") }).click();
  await expect(page.getByText(msg("permisos.confirmar_quitar", { correo }))).toBeVisible();
  await page.getByRole("button", { name: msg("permisos.quitar") }).click();
}

test("otorgar, quitar, último administrador, propio permiso e historial (AC-4.1 a AC-4.7)", async ({ page, browser }, info: TestInfo) => {
  test.skip(info.project.name !== "escritorio", "Cambia los permisos: una sola vez");
  test.setTimeout(120_000);
  await ingresarComo(page, "admin", RUTAS_004.permisos);
  await expect(page.locator(`[data-administrador="${CORREOS.admin}"]`).getByText(msg("permisos.cuenta_actual"))).toBeVisible();
  await sinIncidenciasGraves(page);

  // AC-4.2: otorgar; la cuenta ve "Administración" en su siguiente consulta.
  const usuaria = await como(browser, "usuaria");
  await otorgar(page, CORREOS.usuaria);
  await expect(page.getByText(msg("permisos.otorgado", { correo: CORREOS.usuaria })).first()).toBeVisible();
  await usuaria.reload();
  await expect(usuaria.getByRole("link", { name: msg("nav.administracion") }).first()).toBeAttached();

  // AC-4.3: errores junto al campo.
  await otorgar(page, "nadie@e2e.local");
  await expect(page.getByText(msg("permisos.no_existe"))).toBeVisible();
  await otorgar(page, CORREOS.admin2);
  await expect(page.getByText(msg("permisos.ya_es_admin"))).toBeVisible();

  // AC-4.4, AC-4.5: quitar con confirmación; la sesión abierta pierde el acceso.
  await quitar(page, CORREOS.usuaria);
  await expect(page.getByText(msg("permisos.quitado", { correo: CORREOS.usuaria })).first()).toBeVisible();
  await usuaria.goto(RUTAS_004.permisos);
  await expect(usuaria.getByText(msg("admin.sin_permiso"))).toBeVisible();
  await usuaria.close();

  // RN-18: con admin2 sin permiso, admin es el último y no puede quitarse el suyo.
  await quitar(page, CORREOS.admin2);
  await quitar(page, CORREOS.admin);
  await expect(page.getByText(msg("permisos.ultimo_admin")).first()).toBeVisible();
  await otorgar(page, CORREOS.admin2);

  // AC-4.6: admin2 se quita su propio permiso → inicio con el aviso; admin se lo devuelve.
  const admin2 = await como(browser, "admin2", RUTAS_004.permisos);
  await quitar(admin2, CORREOS.admin2);
  await expect(admin2).toHaveURL(/\/$/);
  await expect(admin2.getByText(msg("permisos.quitado_propio")).first()).toBeVisible();
  await admin2.close();
  await otorgar(page, CORREOS.admin2);

  // AC-4.7: historial del más reciente al más antiguo.
  await page.goto(RUTAS_004.permisos);
  const historial = page.locator("section").filter({ has: page.getByRole("heading", { name: msg("permisos.historial") }) });
  await expect(historial.getByText(msg("permisos.accion_otorgar")).first()).toBeVisible();
  await expect(historial.getByText(msg("permisos.accion_quitar")).first()).toBeVisible();
});

test("la pantalla se ve sin scripts y a 360 px (NFR-002, NFR-003)", async ({ page }, info) => {
  test.skip(!["sin-scripts", "movil"].includes(info.project.name), "Complemento del recorrido");
  await ingresarComo(page, "admin", RUTAS_004.permisos);
  await expect(page.getByRole("heading", { level: 1, name: msg("permisos.titulo") })).toBeVisible();
  await expect(page.getByRole("navigation", { name: msg("nav.ruta") })).toBeVisible();
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
});
