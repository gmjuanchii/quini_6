/**
 * BarraResultados ([005] RN-04, AC-5.3, AC-5.4, contracts/componentes.md § 1): el total
 * (`role="status"`), los filtros aplicados que se quitan de a uno, "Quitar filtros" y, a la derecha,
 * la acción masiva (`children`). Mismo marcado que `templates/ui/_barra_resultados.html`.
 */
import type { ReactNode } from "react";

import { FiltroAplicado, type Filtro } from "@/components/filtro-aplicado";
import { Icono } from "@/components/icono";
import { boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export function BarraResultados({
  rango,
  aplicados = [],
  quitarTodos,
  children,
}: {
  rango: string;
  aplicados?: Filtro[];
  quitarTodos?: string;
  children?: ReactNode;
}) {
  return (
    <div
      className="barra-resultados flex flex-col gap-3 md:flex-row md:flex-wrap md:items-center"
      data-barra-resultados=""
    >
      <p className="m-0 font-medium" role="status">
        {rango}
      </p>
      {aplicados.length > 0 ? (
        <>
          <ul className="m-0 flex list-none flex-wrap gap-2 p-0" aria-label={msg("filtro.lista")}>
            {aplicados.map((f) => (
              <li key={f.quitar}>
                <FiltroAplicado filtro={f} />
              </li>
            ))}
          </ul>
          {quitarTodos ? (
            <a
              data-variante="fantasma"
              href={quitarTodos}
              className={boton({ variante: "fantasma" })}
            >
              <Icono nombre="filter-x" />
              <span>{msg("listado.quitar")}</span>
            </a>
          ) : null}
        </>
      ) : null}
      {children ? <div className="flex flex-col md:ml-auto md:flex-row">{children}</div> : null}
    </div>
  );
}
