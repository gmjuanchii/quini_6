// [005] R-18, T001: capturas de solo lectura de los 40 estados de pantalla de la auditoría (§ 3),
// a 360, 768 y 1280 px en tema claro y oscuro, contra la interfaz de E2E_BASE_URL.
//
// Solo hace solicitudes GET (salvo el ingreso): no cambia datos. Guarda una captura de página
// completa por estado en e2e/capturas/<AAAA-MM-DD>-<interfaz>/ y un medidas.json con el alto de la
// página, el desborde horizontal, el h1, los encabezados, los botones visibles con su alto y, en
// Administración a 360 px, el alto del bloque ruta + "Volver" + título (base de [005] AC-8.3).
//
//   npm run capturas -w e2e                      Django directo (levanta runserver en :8001)
//   E2E_BASE_URL=http://localhost:8080 E2E_INTERFAZ=next npm run capturas -w e2e
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { type Browser, type Page, test } from "@playwright/test";

import { SORTEOS_AMPLIACION } from "../apoyo/datos";
import { ingresarComo, type Perfil, sinTransicionEntreDocumentos } from "../apoyo/sesion";

const ANCHOS = [360, 768, 1280] as const;
const TEMAS = ["claro", "oscuro"] as const;
const SORTEO_PUBLICADO = 3319; // preparar_e2e: 3300 a 3319 publicados (los tres últimos con jugadas)
const SORTEO_CON_BORRADOR = SORTEOS_AMPLIACION.listo; // [004] caso "listo": bloques en borrador
const SORTEO_SIN_HISTORIAL = 3320; // próximo, sin números: historial vacío

type Contexto = { page: Page; enlaces: Map<string, string> };
type Estado = {
  id: string;
  perfil: Perfil | null;
  /** Dirección fija o que se descubre desde otra pantalla (enlaces del listado, del panel…). */
  ruta: string | ((c: Contexto) => Promise<string>);
  /** Acción de solo lectura después de abrir la pantalla (por ejemplo, abrir el menú ⋮). */
  accion?: (page: Page) => Promise<void>;
};

/** Primer href de la pantalla `desde` que coincide con `selector` (se guarda para no repetirlo). */
function descubrir(clave: string, desde: string, selector: string) {
  return async ({ page, enlaces }: Contexto) => {
    const guardado = enlaces.get(clave);
    if (guardado) return guardado;
    await page.goto(desde);
    const href = await page.locator(selector).first().getAttribute("href", { timeout: 10_000 });
    if (!href) throw new Error(`Sin enlace ${selector} en ${desde}`);
    const ruta = new URL(href, page.url()).pathname;
    enlaces.set(clave, ruta);
    return ruta;
  };
}

const PANEL = `/administracion/concursos/${SORTEO_CON_BORRADOR}/`;
const EXTRACCIONES = "/administracion/extracciones/";
const extraccion = descubrir("extraccion", EXTRACCIONES, 'main a[href^="/administracion/extracciones/"][href$="/"]:not([href$="/eliminar/"]):not([href$="/csv/"])');
const jugada = descubrir("jugada", "/mis-jugadas/", 'main a[href^="/mis-jugadas/"]:not([href="/mis-jugadas/nueva/"])');

/** Inventario de la auditoría § 3 (33 pantallas) con sus variantes: 40 estados. */
const ESTADOS: Estado[] = [
  { id: "resultados", perfil: null, ruta: "/resultados/" },
  { id: "buscar-con-coincidencia", perfil: null, ruta: `/resultados/buscar/?numero=${SORTEO_PUBLICADO}` },
  { id: "buscar-sin-coincidencia", perfil: null, ruta: "/resultados/buscar/?numero=9999" },
  { id: "detalle-sorteo", perfil: null, ruta: `/resultados/${SORTEO_PUBLICADO}/` },
  { id: "estadisticas", perfil: null, ruta: "/estadisticas/" },
  { id: "estadisticas-numero", perfil: null, ruta: "/estadisticas/?numero=7" },
  { id: "ingresar", perfil: null, ruta: "/ingresar/" },
  { id: "crear-cuenta", perfil: null, ruta: "/registrarse/" },
  { id: "404", perfil: null, ruta: "/no-hay-tal/" },
  { id: "404-sorteo", perfil: null, ruta: "/resultados/1/" },
  { id: "403", perfil: "usuaria", ruta: "/administracion/" },
  { id: "mis-jugadas", perfil: "usuaria", ruta: "/mis-jugadas/" },
  { id: "mis-jugadas-vacia", perfil: "sinjugadas", ruta: "/mis-jugadas/" },
  { id: "registrar-jugada", perfil: "usuaria", ruta: "/mis-jugadas/nueva/" },
  { id: "detalle-jugada", perfil: "usuaria", ruta: jugada },
  { id: "editar-jugada", perfil: "usuaria", ruta: async (c) => `${await jugada(c)}editar/` },
  { id: "eliminar-jugada", perfil: "usuaria", ruta: async (c) => `${await jugada(c)}eliminar/` },
  { id: "administracion", perfil: "admin", ruta: "/administracion/" },
  { id: "sorteos", perfil: "admin", ruta: "/administracion/concursos/" },
  { id: "sorteos-filtrado", perfil: "admin", ruta: "/administracion/concursos/?anio=2024&revision=listo" },
  { id: "sorteos-error", perfil: "admin", ruta: "/administracion/concursos/?numero_desde=abc" },
  {
    id: "sorteos-menu",
    perfil: "admin",
    ruta: "/administracion/concursos/",
    accion: async (page) => {
      await page.locator("main details.menu-acciones > summary").first().click();
    },
  },
  { id: "panel-publicado", perfil: "admin", ruta: `/administracion/concursos/${SORTEO_PUBLICADO}/` },
  { id: "panel-borrador", perfil: "admin", ruta: PANEL },
  { id: "numeros", perfil: "admin", ruta: descubrir("numeros", PANEL, 'main a[href$="/numeros/"]') },
  { id: "premios", perfil: "admin", ruta: descubrir("premios", PANEL, 'main a[href$="/premios/"]') },
  { id: "publicar", perfil: "admin", ruta: descubrir("publicar", PANEL, 'main a[href$="/publicar/"]') },
  { id: "modificar", perfil: "admin", ruta: `/administracion/concursos/${SORTEO_PUBLICADO}/modificar/` },
  { id: "historial", perfil: "admin", ruta: `/administracion/concursos/${SORTEO_SIN_HISTORIAL}/historial/` },
  { id: "eliminar-sorteo", perfil: "admin", ruta: `/administracion/concursos/${SORTEO_PUBLICADO}/eliminar/` },
  { id: "cargar-a-mano", perfil: "admin", ruta: "/administracion/concursos/nuevo/" },
  { id: "cargar-sorteo", perfil: "admin", ruta: "/administracion/cargas/" },
  { id: "extracciones", perfil: "admin", ruta: EXTRACCIONES },
  { id: "extracciones-filtrado", perfil: "admin", ruta: `${EXTRACCIONES}?estado=con_error` },
  { id: "extraccion", perfil: "admin", ruta: extraccion },
  {
    id: "extraccion-sorteo",
    perfil: "admin",
    ruta: async ({ page, enlaces }) => {
      // La primera extracción del listado puede no tener sorteos (en curso o "Sin sorteos"):
      // se toma la primera que tenga un enlace a un sorteo extraído.
      const guardado = enlaces.get("extraccion-sorteo");
      if (guardado) return guardado;
      await page.goto(EXTRACCIONES);
      const candidatas = await page
        .locator('main a[href^="/administracion/extracciones/"][href$="/"]:not([href$="/eliminar/"])')
        .evaluateAll((as) => [...new Set(as.map((a) => a.getAttribute("href") ?? ""))]);
      for (const candidata of candidatas.filter((h) => /\/extracciones\/\d+\/$/.test(h))) {
        await page.goto(candidata);
        const sorteo = page.locator('main a[href*="/sorteos/"]').first();
        if (await sorteo.count()) {
          const ruta = new URL((await sorteo.getAttribute("href")) ?? "", page.url()).pathname;
          enlaces.set("extraccion-sorteo", ruta);
          return ruta;
        }
      }
      throw new Error("Ninguna extracción tiene sorteos extraídos");
    },
  },
  {
    // Una extracción terminada (la de "Sorteo de una extracción"): la que está en curso no se puede
    // eliminar y la pantalla redirige al listado (línea base del 30/11/2026).
    id: "eliminar-extraccion",
    perfil: "admin",
    ruta: async (c) => {
      const sorteo = await ESTADOS_POR_ID["extraccion-sorteo"](c);
      return `${sorteo.replace(/sorteos\/\d+\/$/, "")}eliminar/`;
    },
  },
  { id: "permisos", perfil: "admin", ruta: "/administracion/permisos/" },
  {
    id: "quitar-permiso",
    perfil: "admin",
    ruta: descubrir("quitar", "/administracion/permisos/", 'main a[href$="/quitar/"]'),
  },
  { id: "sorteo-inexistente-admin", perfil: "admin", ruta: "/administracion/concursos/1/" },
];

const ESTADOS_POR_ID = Object.fromEntries(
  ESTADOS.filter((e) => typeof e.ruta !== "string").map((e) => [e.id, e.ruta as (c: Contexto) => Promise<string>]),
);

const fecha = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Argentina/Buenos_Aires" }).format(new Date());
const interfaz = process.env.E2E_INTERFAZ ?? (process.env.E2E_BASE_URL ? "enrutador" : "django");
const carpeta = resolve(process.cwd(), "capturas", `${fecha}-${interfaz}`);

type Medida = Awaited<ReturnType<typeof medir>> & { estado: string; ruta: string; ancho: number; tema: string };

/** Suma las medidas de un ancho y un tema a medidas.json (reemplaza las de una corrida anterior). */
function guardarMedidas(nuevas: Medida[]) {
  const archivo = resolve(carpeta, "medidas.json");
  const previas: Medida[] = existsSync(archivo) ? JSON.parse(readFileSync(archivo, "utf8")).medidas : [];
  const [{ ancho, tema }] = nuevas;
  const medidas = [...previas.filter((m) => m.ancho !== ancho || m.tema !== tema), ...nuevas];
  const base = process.env.E2E_BASE_URL ?? "django";
  writeFileSync(archivo, JSON.stringify({ fecha, interfaz, base, estados: ESTADOS.length, medidas }, null, 2), "utf8");
}

async function medir(page: Page) {
  return page.evaluate(() => {
    const visible = (e: Element) => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== "hidden";
    };
    const texto = (e: Element) => (e.textContent ?? "").replace(/\s+/g, " ").trim();
    const botones = Array.from(
      document.querySelectorAll(
        'main button, main input[type="submit"], main [data-variante], main a[class*="rounded-control"][class*="font-semibold"], main summary',
      ),
    )
      .filter(visible)
      .map((e) => ({
        texto: e.getAttribute("aria-label") ?? texto(e),
        alto: Math.round(e.getBoundingClientRect().height),
        principal:
          e.getAttribute("data-variante") === "principal" || (e.getAttribute("class") ?? "").includes("bg-primary-solid"),
      }));
    // Bloque ruta + "Volver" + título ([005] AC-8.3): del borde superior del primero al inferior del h1.
    const ruta = document.querySelector('main nav[aria-label="Ruta de navegación"]');
    const h1 = document.querySelector("main h1");
    const bloque = ruta && h1 ? Math.round(h1.getBoundingClientRect().bottom - ruta.getBoundingClientRect().top) : null;
    return {
      url: location.pathname + location.search,
      alto: document.documentElement.scrollHeight,
      anchoDesplazamiento: document.documentElement.scrollWidth,
      anchoVisible: document.documentElement.clientWidth,
      h1: h1 ? texto(h1) : null,
      encabezados: Array.from(document.querySelectorAll("main h1, main h2, main h3")).filter(visible).map(texto),
      botones,
      bloqueEncabezado: bloque,
    };
  });
}

async function recorrer(browser: Browser, ancho: number, tema: (typeof TEMAS)[number]) {
  const medidas: Medida[] = [];
  const perfiles = [...new Set(ESTADOS.map((e) => e.perfil))];
  for (const perfil of perfiles) {
    const contexto = await browser.newContext({
      viewport: { width: ancho, height: 800 },
      colorScheme: tema === "oscuro" ? "dark" : "light",
      locale: "es-AR",
      timezoneId: "America/Argentina/Buenos_Aires",
    });
    const page = await contexto.newPage();
    page.setDefaultTimeout(15_000);
    if (perfil) await ingresarComo(page, perfil);
    const c: Contexto = { page, enlaces: new Map() };
    for (const estado of ESTADOS.filter((e) => e.perfil === perfil)) {
      const numero = String(ESTADOS.indexOf(estado) + 1).padStart(2, "0");
      const ruta = typeof estado.ruta === "string" ? estado.ruta : await estado.ruta(c);
      await page.goto(ruta);
      await page.waitForLoadState("networkidle", { timeout: 5_000 }).catch(() => undefined);
      await sinTransicionEntreDocumentos(page);
      if (estado.accion) await estado.accion(page);
      await page.mouse.move(0, 0);
      await page.screenshot({
        path: resolve(carpeta, `${numero}-${estado.id}-${ancho}-${tema}.jpg`),
        fullPage: true,
        type: "jpeg",
        quality: 70,
      });
      medidas.push({ estado: estado.id, ruta, ancho, tema, ...(await medir(page)) });
    }
    await contexto.close();
  }
  guardarMedidas(medidas);
}

test.beforeAll(() => {
  mkdirSync(carpeta, { recursive: true });
});

for (const tema of TEMAS) {
  for (const ancho of ANCHOS) {
    test(`capturas ${ancho} px, tema ${tema}`, async ({ browser }) => {
      await recorrer(browser, ancho, tema);
    });
  }
}
