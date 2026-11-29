/**
 * InsigniaRevision ([004] FR-033, AC-7.1 a AC-7.4, contracts/componentes.md § 4.1): mismo marcado
 * que `templates/ui/_insignia_revision.html`. Icono decorativo + texto completo (la situación y, si
 * corresponde, la cantidad de bloques); la variante sale de `ui/variantes.json`. Nunca solo color.
 */
import { Icono, type NombreIcono } from "@/components/icono";
import { insignia, type VarianteInsignia } from "@/components/ui/variantes";

export type Revision = {
  situacion: string;
  texto: string;
  bloques: number;
  clase: string;
  icono: string;
};

export function InsigniaRevision({ revision }: { revision: Revision }) {
  return (
    <span
      className={insignia({ variante: revision.clase as VarianteInsignia })}
      data-revision={revision.situacion}
    >
      <Icono nombre={revision.icono as NombreIcono} className="size-4 shrink-0" />
      <span>{revision.texto}</span>
    </span>
  );
}
