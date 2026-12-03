/**
 * EmptyState ([003] RN-06, AC-8.1 a AC-8.4, FR-025, FR-026, contracts/componentes.md): mismo
 * marcado que `templates/ui/_estado_vacio.html`. `sin_resultados` nombra el filtro y ofrece
 * "Limpiar filtros"; `sin_datos` ofrece una acción solo si el perfil la tiene permitida.
 */
import Link from "next/link";

import { Icono, type NombreIcono } from "@/components/icono";
import { boton, vacio } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

type Accion = { texto: string; href: string; icono?: NombreIcono };

export function EmptyState({
  variante = "sin_datos",
  icono,
  titulo,
  explicacion,
  nota,
  limpiarHref,
  limpiarTexto,
  accion,
  accionSecundaria,
  nivel = 2,
}: {
  variante?: "sin_datos" | "sin_resultados";
  /** [005] AC-6.9, UX-SIS-05: 3 dentro de una sección que ya tiene su h2. */
  nivel?: 2 | 3;
  icono?: NombreIcono;
  titulo: string;
  explicacion?: string;
  nota?: string;
  limpiarHref?: string;
  /** [004] AC-6.9: "Quitar filtros" en lugar de "Limpiar filtros". */
  limpiarTexto?: string;
  accion?: Accion;
  accionSecundaria?: Accion;
}) {
  const nombreIcono = icono ?? (variante === "sin_resultados" ? "filter-x" : "info");
  const Titulo = nivel === 3 ? "h3" : "h2";
  return (
    <div
      className={vacio({ variante })}
      data-estado-vacio={variante}
      data-icono-vacio={nombreIcono}
    >
      <span className="flex size-16 items-center justify-center rounded-full bg-muted text-muted-foreground">
        <Icono nombre={nombreIcono} className="size-8" />
      </span>
      <Titulo className="m-0 text-lg">{titulo}</Titulo>
      {explicacion && <p className="m-0 max-w-prose text-muted-foreground">{explicacion}</p>}
      {variante === "sin_resultados" && limpiarHref && (
        <div className="mt-2">
          <Link
            data-variante="secundario"
            href={limpiarHref}
            className={boton({ variante: "secundario" })}
          >
            <Icono nombre="filter-x" />
            <span>{limpiarTexto ?? msg("vacio.filtro.accion")}</span>
          </Link>
        </div>
      )}
      {variante === "sin_datos" && (accion || accionSecundaria) && (
        <div className="mt-2 flex flex-wrap justify-center gap-3">
          {accion && (
            <Link
              data-variante="principal"
              href={accion.href}
              className={boton({ variante: "principal" })}
            >
              <Icono nombre={accion.icono ?? "plus"} />
              <span>{accion.texto}</span>
            </Link>
          )}
          {accionSecundaria && (
            <Link
              data-variante="secundario"
              href={accionSecundaria.href}
              className={boton({ variante: "secundario" })}
            >
              <span>{accionSecundaria.texto}</span>
            </Link>
          )}
        </div>
      )}
      {nota && <p className="m-0 max-w-prose text-sm text-muted-foreground">{nota}</p>}
    </div>
  );
}
