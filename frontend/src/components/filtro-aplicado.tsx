/**
 * FiltroAplicado ([005] RN-04, contracts/componentes.md § 1): enlace común (no `Link`: el destino es
 * una dirección GET del listado) que lleva al mismo listado sin ese filtro. Píldora con borde de
 * campo, texto visible primero y la x decorativa al final; nombre accesible "‹texto›, quitar filtro"
 * (FR-007). Mismo marcado que `templates/ui/_filtro_aplicado.html`.
 */
import { Icono } from "@/components/icono";
import { boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export type Filtro = { texto: string; quitar: string };

export function FiltroAplicado({ filtro }: { filtro: Filtro }) {
  return (
    <a
      href={filtro.quitar}
      data-variante="secundario"
      className={boton({ variante: "secundario", tamano: "sm" })}
      aria-label={msg("filtro.quitar_nombre", { filtro: filtro.texto })}
      data-filtro-aplicado=""
    >
      <span>{filtro.texto}</span>
      <Icono nombre="x" className="size-4 shrink-0" />
    </a>
  );
}
