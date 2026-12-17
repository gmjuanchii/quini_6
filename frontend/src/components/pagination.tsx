/**
 * Pagination ([005] RN-10, R-07, contracts/componentes.md § 2; [003] AC-9.2, RN-07): una sola
 * variante, componente de servidor con el mismo marcado que `templates/ui/_paginacion.html`. Números
 * con la actual señalada, "Anterior", "Siguiente" y "Página N de M"; ventana: primera, última,
 * actual ± 1 y "…"; por debajo de 768 px solo la primera, la actual y la última. Enlaces `<a>`
 * comunes (no `next/link`): la navegación del cliente no fija el punto de partida del foco en el
 * ancla de HU-10 (R-07). Conserva filtros y orden; `ancla` agrega `#‹id›`. [006] T049: la página
 * actual se rellena con `primary-solid` (el del botón principal), no con `primary`, que en el tema
 * oscuro es el celeste claro de los enlaces y no contrasta con el texto blanco.
 */
import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";
import { conParametros, paginasVisibles, type Parametros } from "@/lib/tablas";
import { cn } from "@/lib/utils";

const ENLACE =
  "inline-flex min-h-control min-w-control items-center justify-center gap-2 rounded-control border border-border bg-surface px-3 font-medium text-foreground no-underline hover:bg-muted";

export function Pagination({
  pagina,
  paginas,
  parametros,
  ancla,
}: {
  pagina: number;
  paginas: number;
  parametros: Parametros;
  ancla?: string;
}) {
  if (paginas <= 1) return null;
  const destino = (n: number) =>
    conParametros(parametros, { pagina: n }) + (ancla ? `#${ancla}` : "");
  return (
    <nav
      aria-label={msg("pag.nav")}
      className="paginacion flex flex-wrap items-center justify-between gap-3"
      data-paginacion=""
    >
      <div className="flex flex-wrap items-center gap-1">
        {pagina > 1 ? (
          <a href={destino(pagina - 1)} className={ENLACE} rel="prev">
            <Icono nombre="arrow-left" />
            <span>{msg("pag.anterior")}</span>
          </a>
        ) : (
          <a className={cn(ENLACE, "pointer-events-none opacity-50")} aria-disabled="true">
            <Icono nombre="arrow-left" />
            <span>{msg("pag.anterior")}</span>
          </a>
        )}
        <ol className="m-0 flex list-none flex-wrap items-center gap-1 p-0" data-numeros-pagina="">
          {paginasVisibles(pagina, paginas).map((v, i) =>
            v === null ? (
              <li key={`salto-${i}`} aria-hidden="true" className="px-1 text-muted-foreground">
                …
              </li>
            ) : (
              <li key={v.n} className={v.vecina ? "max-md:hidden" : undefined}>
                <a
                  href={destino(v.n)}
                  aria-label={msg("pag.ir_a", { n: v.n })}
                  aria-current={v.n === pagina ? "page" : undefined}
                  className={cn(
                    ENLACE,
                    v.n === pagina &&
                      "border-primary-solid bg-primary-solid text-primary-foreground hover:bg-primary-solid",
                  )}
                >
                  {v.n}
                </a>
              </li>
            ),
          )}
        </ol>
        {pagina < paginas ? (
          <a href={destino(pagina + 1)} className={ENLACE} rel="next">
            <span>{msg("pag.siguiente")}</span>
            <Icono nombre="arrow-right" />
          </a>
        ) : (
          <a className={cn(ENLACE, "pointer-events-none opacity-50")} aria-disabled="true">
            <span>{msg("pag.siguiente")}</span>
            <Icono nombre="arrow-right" />
          </a>
        )}
      </div>
      <p className="m-0 text-sm text-muted-foreground">
        {msg("pag.pagina", { n: pagina, m: paginas })}
      </p>
    </nav>
  );
}
