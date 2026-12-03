/**
 * SeccionDetalle ([005] RN-07, AC-6.3, contracts/componentes.md § 1): una parte de un detalle, con su
 * título (h2 o h3) y un separador de 1 px, sin caja. Mismo marcado que `templates/ui/_seccion.html`.
 */
import type { ReactNode } from "react";

export function SeccionDetalle({
  id,
  titulo,
  nivel = 2,
  acciones,
  sinTraducir = false,
  ancla,
  children,
}: {
  id: string;
  titulo: string;
  nivel?: 2 | 3;
  acciones?: ReactNode;
  /** El título es un nombre propio (una modalidad): `translate="no"` ([005] T107). */
  sinTraducir?: boolean;
  /** `id` de la sección, para enlazarla (p. ej. `modalidad-primer-sorteo`). */
  ancla?: string;
  children?: ReactNode;
}) {
  const Titulo = nivel === 3 ? "h3" : "h2";
  return (
    <section className="seccion-detalle" id={ancla} aria-labelledby={id} data-seccion="">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Titulo id={id} className="m-0" translate={sinTraducir ? "no" : undefined}>
          {titulo}
        </Titulo>
        {acciones ? <div className="flex flex-col gap-2 md:flex-row">{acciones}</div> : null}
      </div>
      {children}
    </section>
  );
}
