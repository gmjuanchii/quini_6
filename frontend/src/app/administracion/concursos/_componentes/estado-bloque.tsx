/**
 * Estado de un bloque en el panel del sorteo, con el mismo marcado y texto que
 * `templates/resultados/admin/_estado.html` ([005] AC-1.6, UX-PAR-02): la insignia del estado y,
 * si el bloque publicado tiene una corrección en preparación, la insignia `info` junto a ella.
 * [005] RN-05, AC-6.6, T106: la insignia común (`Insignia`) con la variante y el icono de
 * ui/patrones.md § 4.5, que viven en `INSIGNIA_BLOQUE` (único lugar en esta interfaz).
 */
import type { NombreIcono } from "@/components/icono";
import { Insignia, type DatosInsignia } from "@/components/status-badge";
import { msg } from "@/lib/mensajes";

/** ui/patrones.md § 4.5, "Bloque (admin)": el mismo cuadro que `INSIGNIA_BLOQUE` de Django. */
type DatosEstado = { variante: DatosInsignia["variante"]; icono: NombreIcono };
const SIN_CARGAR: DatosEstado = { variante: "neutral", icono: "circle-dashed" };

export const INSIGNIA_BLOQUE: Record<string, DatosEstado> = {
  SIN_CARGAR,
  BORRADOR: { variante: "warning", icono: "triangle-alert" },
  OBSERVADO: { variante: "warning", icono: "triangle-alert" },
  PUBLICADO: { variante: "success", icono: "circle-check" },
  EN_REVISION: { variante: "warning", icono: "triangle-alert" },
};

export function EstadoBloque({
  estado,
  correccionEnPreparacion,
}: {
  estado: { codigo: string; texto: string };
  correccionEnPreparacion: boolean;
}) {
  const insignia = INSIGNIA_BLOQUE[estado.codigo] ?? SIN_CARGAR;
  return (
    <span className="inline-flex flex-wrap items-center gap-2" data-estado-bloque={estado.codigo}>
      <Insignia texto={estado.texto} variante={insignia.variante} icono={insignia.icono} />
      {correccionEnPreparacion ? " " : null}
      {correccionEnPreparacion ? (
        <Insignia texto={msg("rot.adm_correccion_insignia")} variante="info" icono="info" />
      ) : null}
    </span>
  );
}
