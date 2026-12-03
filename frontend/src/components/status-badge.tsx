/**
 * StatusBadge ([003] AC-1.1, AC-1.2, FR-001, FR-002, contracts/componentes.md): el mismo marcado y
 * clases que `templates/ui/_insignia_estado.html`. Texto + icono + color; la explicación (RN-02)
 * aparece al cursor y al foco, y el lector de pantalla la lee por `aria-describedby`. Funciona sin
 * scripts (solo CSS).
 */
import { Icono, type NombreIcono } from "@/components/icono";
import { insignia } from "@/components/ui/variantes";
import { cn } from "@/lib/utils";

export type Etiqueta = {
  valor: "en_curso" | "finalizada" | "con_advertencias" | "sin_sorteos" | "con_error";
  slug: string;
  texto: string;
  explicacion: string;
  variante: "info" | "success" | "warning" | "neutral" | "danger";
  requiere_revision: boolean;
};

/** data-model § 2: icono de cada etiqueta. */
export const ICONO_ETIQUETA: Record<Etiqueta["valor"], NombreIcono> = {
  en_curso: "loader-circle",
  finalizada: "circle-check",
  con_advertencias: "triangle-alert",
  sin_sorteos: "circle-dashed",
  con_error: "circle-x",
};

export function StatusBadge({ etiqueta, id }: { etiqueta: Etiqueta; id: string | number }) {
  const icono = ICONO_ETIQUETA[etiqueta.valor];
  return (
    <span className="group relative inline-flex" data-insignia-estado={etiqueta.slug}>
      <span
        tabIndex={0}
        className={cn(
          insignia({ variante: etiqueta.variante }),
          "cursor-help focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring",
        )}
        aria-describedby={`explicacion-${id}`}
      >
        <Icono
          nombre={icono}
          className={cn("size-4 shrink-0", icono === "loader-circle" && "motion-safe:animate-spin")}
        />
        <span>{etiqueta.texto}</span>
      </span>
      <span
        role="tooltip"
        id={`explicacion-${id}`}
        className="absolute top-full left-0 z-20 mt-2 hidden w-64 max-w-[calc(100vw-2rem)] rounded-control bg-foreground px-3 py-2 text-sm font-normal text-background shadow-2 group-focus-within:block group-hover:block"
      >
        {etiqueta.explicacion}
      </span>
    </span>
  );
}

/** Insignia genérica ([005] RN-05, ui/patrones.md § 4.5), como `templates/ui/_insignia.html`. */
export type DatosInsignia = {
  texto: string;
  variante: NonNullable<Parameters<typeof insignia>[0]>["variante"];
  icono?: NombreIcono;
};

export function Insignia({
  texto,
  variante,
  icono,
  situacion,
}: DatosInsignia & { situacion?: string }) {
  return (
    <span className={insignia({ variante })} data-insignia="" data-revision={situacion}>
      {icono ? <Icono nombre={icono} className="size-4 shrink-0" /> : null}
      <span>{texto}</span>
    </span>
  );
}

/** [005] RN-05, R-10, T108, T117 (ui/patrones.md § 4.5): la clase de estado que entrega la API
 * (`clase`: "estado--success" y los sinónimos de [003]) → variante e icono de la insignia común.
 * Lo mismo que `INSIGNIA_DE_CLASE` de `quini6/templatetags/ui.py`. */
const INSIGNIA_DE_CLASE: Record<string, [DatosInsignia["variante"], NombreIcono]> = {
  "estado--neutral": ["neutral", "circle-dashed"],
  "estado--sin-premio": ["neutral", "circle-dashed"],
  "estado--determinacion": ["neutral", "loader-circle"],
  "estado--success": ["success", "circle-check"],
  "estado--con-premio": ["success", "circle-check"],
  "estado--warning": ["warning", "triangle-alert"],
  "estado--pendiente": ["warning", "triangle-alert"],
  "estado--danger": ["danger", "circle-x"],
  "estado--revision": ["danger", "circle-x"],
  "estado--info": ["info", "info"],
  "estado--corregido": ["info", "info"],
};

export function insigniaDeClase(texto: string, clase: string): DatosInsignia {
  const [variante, icono] = INSIGNIA_DE_CLASE[clase] ?? ["neutral", "circle-dashed"];
  return { texto, variante, icono };
}

/** [004] AC-7.1 a AC-7.4, [005] T053: la situación de revisión de un sorteo, como insignia común
 * (`vista_revision` de `resultados/consultas.py`: texto, variante e icono). */
export type Revision = {
  situacion: string;
  texto: string;
  bloques: number;
  clase: string;
  icono: string;
};

export function InsigniaRevision({ revision }: { revision: Revision }) {
  return (
    <Insignia
      texto={revision.texto}
      variante={revision.clase as DatosInsignia["variante"]}
      icono={revision.icono as NombreIcono}
      situacion={revision.situacion}
    />
  );
}
