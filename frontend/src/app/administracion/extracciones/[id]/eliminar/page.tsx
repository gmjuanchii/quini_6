/**
 * Eliminar extracción en una página aparte ([003] AC-2.3, componentes.md § 4; [005] HU-03, T066):
 * la versión sin scripts (y la que se ve al abrir la dirección directamente), con la ruta hasta el
 * detalle de la extracción, "Volver" a él y la Confirmacion (h1 con la pregunta, UX-NAV-03). Con
 * scripts, la ruta interceptada `@modal/(.)[id]/eliminar` muestra la misma Confirmacion en un diálogo.
 */
import type { Metadata } from "next";

import { PageHeader } from "@/components/page-header";
import { msg } from "@/lib/mensajes";

import {
  ConfirmacionEliminar,
  extraccionAEliminar,
  nivelesEliminar,
} from "../../_componentes/eliminar";

export const metadata: Metadata = { title: msg("ext.eliminar_titulo") };

export default async function EliminarExtraccion({ params }: { params: Promise<{ id: string }> }) {
  const e = await extraccionAEliminar((await params).id);
  return (
    <>
      <PageHeader niveles={nivelesEliminar(e)} conTitulo={false} />
      <ConfirmacionEliminar e={e} />
    </>
  );
}
