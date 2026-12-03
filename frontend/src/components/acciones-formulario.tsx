/**
 * AccionesFormulario ([005] RN-01, RN-02, T075, ui/patrones.md § 3.3): pie de formulario con el
 * mismo marcado que `templates/ui/_acciones_formulario.html`. "Cancelar" (botón secundario,
 * `data-cancelar`, primero en el DOM) y la acción (`children`) a su derecha desde 768 px; por
 * debajo, la acción arriba y "Cancelar" debajo, los dos a todo el ancho. Componente de servidor.
 */
import Link from "next/link";
import type { ReactNode } from "react";

import { accionesFormulario, boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export function AccionesFormulario({
  cancelar,
  children,
}: {
  /** Dirección de "Cancelar"; sin ella, solo la acción. */
  cancelar?: string;
  children: ReactNode;
}) {
  return (
    <div className={accionesFormulario()}>
      {cancelar ? (
        <Link
          href={cancelar}
          data-variante="secundario"
          data-cancelar=""
          className={boton({ variante: "secundario" })}
        >
          {msg("rot.cancelar")}
        </Link>
      ) : null}
      {children}
    </div>
  );
}
