/**
 * Preferencia de tema ([003] HU-12, R-14, data-model § 4): la misma cookie `quini6_tema` que
 * `quini6/tema.py`. Es lo único que se recuerda en el navegador (NFR-008).
 */
export const COOKIE_TEMA = "quini6_tema";
export const DURACION_TEMA = 400 * 24 * 60 * 60; // 400 días

export type Tema = "claro" | "oscuro" | "dispositivo";

/** [005] AC-2.7, R-16: color de la barra del navegador = fondo de cada tema (como `quini6/tema.py`). */
// [005] HU-09, T160 (contracts/tokens.md § 4): el fondo de cada tema.
export const COLOR_TEMA = { claro: "#FAFAF9", oscuro: "#161616" } as const;

/** `themeColor` del viewport: uno con el tema elegido; dos con `media` si sigue al dispositivo. */
export function colorDeBarra(tema: Tema): string | { media: string; color: string }[] {
  if (tema === "claro" || tema === "oscuro") return COLOR_TEMA[tema];
  return [
    { media: "(prefers-color-scheme: light)", color: COLOR_TEMA.claro },
    { media: "(prefers-color-scheme: dark)", color: COLOR_TEMA.oscuro },
  ];
}

/** `claro`, `oscuro` o `dispositivo` (sin cookie o con un valor inválido), como `tema_de()`. */
export function temaDe(valor: string | undefined): Tema {
  return valor === "claro" || valor === "oscuro" ? valor : "dispositivo";
}

/** Aplica el tema al instante y guarda la cookie (solo en el navegador). */
export function aplicarTema(valor: Tema): void {
  const raiz = document.documentElement;
  const seguro = window.location.protocol === "https:" ? "; Secure" : "";
  if (valor === "claro" || valor === "oscuro") {
    raiz.setAttribute("data-theme", valor);
    document.cookie = `${COOKIE_TEMA}=${valor}; Path=/; Max-Age=${DURACION_TEMA}; SameSite=Lax${seguro}`;
  } else {
    raiz.removeAttribute("data-theme");
    document.cookie = `${COOKIE_TEMA}=; Path=/; Max-Age=0; SameSite=Lax${seguro}`;
  }
  // [005] AC-2.7: la barra del navegador sigue al tema elegido.
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => m.remove());
  const color = colorDeBarra(valor);
  for (const { media, color: c } of typeof color === "string" ? [{ media: "", color }] : color) {
    const meta = document.createElement("meta");
    meta.name = "theme-color";
    if (media) meta.media = media;
    meta.content = c;
    document.head.append(meta);
  }
}
