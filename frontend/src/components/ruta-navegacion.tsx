/**
 * RutaNavegacion ([004] FR-005, AC-3.5, contracts/componentes.md § 1): componente de servidor con
 * el mismo marcado que `templates/ui/_ruta_navegacion.html`. Los niveles anteriores son enlaces;
 * el último es la página actual (`aria-current="page"`); el separador › es decorativo.
 */
import Link from "next/link";

import { msg } from "@/lib/mensajes";

export type NivelRuta = { texto: string; href?: string };

export function RutaNavegacion({ niveles }: { niveles: NivelRuta[] }) {
  return (
    <nav aria-label={msg("nav.ruta")} className="mb-4 text-sm">
      <ol className="flex flex-wrap items-center gap-x-2 gap-y-1">
        {niveles.map((nivel, i) => {
          const ultimo = i === niveles.length - 1;
          return (
            <li key={`${i}-${nivel.texto}`} className="inline-flex min-w-0 items-center gap-2">
              {nivel.href && !ultimo ? (
                <>
                  <Link
                    href={nivel.href}
                    className="inline-flex min-h-6 items-center break-words text-primary underline-offset-2 hover:underline focus-visible:underline"
                  >
                    {nivel.texto}
                  </Link>
                  <span aria-hidden="true" className="text-muted-foreground">
                    ›
                  </span>
                </>
              ) : (
                <span aria-current="page" className="font-medium break-words text-foreground">
                  {nivel.texto}
                </span>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
