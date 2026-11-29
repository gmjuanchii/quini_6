/**
 * Pagination ([003] AC-9.2, RN-07, contracts/componentes.md): igual que `templates/ui/_paginacion.html`.
 * Enlaces con los parámetros actuales (filtro y orden), así funciona sin scripts. Solo se muestra si
 * hay más de una página. Con `numeros` ([004] AC-6.1) muestra además los números de página (la
 * primera, la última y dos a cada lado de la actual), con la actual señalada (`aria-current`).
 */
import Link from "next/link";

import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";
import { conParametros, type Parametros } from "@/lib/tablas";
import { cn } from "@/lib/utils";

const ENLACE =
  "inline-flex min-h-control items-center gap-2 rounded-control border border-border bg-surface px-3 font-medium text-foreground no-underline hover:bg-muted";

/** Igual que el filtro `paginas_visibles` de Django: `null` marca un salto ("…"). */
export function paginasVisibles(pagina: number, paginas: number): (number | null)[] {
  const visibles = new Set([1, paginas]);
  for (let n = Math.max(1, pagina - 2); n <= Math.min(paginas, pagina + 2); n++) visibles.add(n);
  const resultado: (number | null)[] = [];
  for (const n of [...visibles].sort((a, b) => a - b)) {
    const ultimo = resultado[resultado.length - 1];
    if (resultado.length && n - (ultimo ?? 0) > 1) resultado.push(null);
    resultado.push(n);
  }
  return resultado;
}

export function Pagination({
  pagina,
  paginas,
  parametros,
  numeros = false,
}: {
  pagina: number;
  paginas: number;
  parametros: Parametros;
  numeros?: boolean;
}) {
  if (paginas <= 1) return null;
  const anterior = pagina > 1;
  const siguiente = pagina < paginas;
  return (
    <nav aria-label="Paginación" className="flex flex-wrap items-center justify-between gap-3">
      {anterior ? (
        <Link
          href={conParametros(parametros, { pagina: pagina - 1 })}
          className={ENLACE}
          rel="prev"
        >
          <Icono nombre="arrow-left" />
          <span>{msg("pag.anterior")}</span>
        </Link>
      ) : (
        <a className={cn(ENLACE, "pointer-events-none opacity-50")} aria-disabled="true">
          <Icono nombre="arrow-left" />
          <span>{msg("pag.anterior")}</span>
        </a>
      )}
      {numeros ? (
        <ol className="m-0 flex list-none flex-wrap items-center gap-1 p-0" data-numeros-pagina="">
          {paginasVisibles(pagina, paginas).map((n, i) =>
            n === null ? (
              <li key={`salto-${i}`} aria-hidden="true" className="px-1 text-muted-foreground">
                …
              </li>
            ) : (
              <li key={n}>
                <Link
                  href={conParametros(parametros, { pagina: n })}
                  aria-current={n === pagina ? "page" : undefined}
                  className={cn(
                    ENLACE,
                    "min-w-control justify-center",
                    n === pagina &&
                      "border-primary bg-primary text-primary-foreground hover:bg-primary",
                  )}
                >
                  {n}
                </Link>
              </li>
            ),
          )}
        </ol>
      ) : (
        <p className="m-0 text-sm text-muted-foreground">
          {msg("pag.pagina", { n: pagina, m: paginas })}
        </p>
      )}
      {siguiente ? (
        <Link
          href={conParametros(parametros, { pagina: pagina + 1 })}
          className={ENLACE}
          rel="next"
        >
          <span>{msg("pag.siguiente")}</span>
          <Icono nombre="arrow-right" />
        </Link>
      ) : (
        <a className={cn(ENLACE, "pointer-events-none opacity-50")} aria-disabled="true">
          <span>{msg("pag.siguiente")}</span>
          <Icono nombre="arrow-right" />
        </a>
      )}
    </nav>
  );
}
