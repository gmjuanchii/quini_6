/**
 * "Quitar permiso" en Next.js ([004] AC-4.4, FR-027): la página aparte, como
 * `templates/cuentas/permisos_quitar.html`. Funciona sin scripts.
 */
import type { Metadata } from "next";

import { RutaNavegacion } from "@/components/ruta-navegacion";
import { msg } from "@/lib/mensajes";

import { CuerpoQuitar, cuentaAQuitar, INICIO, textoQuitar } from "../../_componentes/quitar";

export const metadata: Metadata = { title: msg("permisos.quitar") };

export default async function QuitarPermiso({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const cuenta = await cuentaAQuitar(id);
  return (
    <>
      <RutaNavegacion
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("permisos.titulo"), href: INICIO },
          { texto: msg("permisos.quitar") },
        ]}
      />
      <section
        className="mx-auto mt-4 max-w-formulario rounded-card bg-surface p-6 shadow-1"
        role="alertdialog"
        aria-labelledby="dialogo-titulo"
        aria-describedby="dialogo-texto"
      >
        <div className="flex flex-col gap-4" data-confirmacion="">
          <h1 id="dialogo-titulo" className="text-2xl font-semibold">
            {textoQuitar(cuenta)}
          </h1>
          <div id="dialogo-texto" className="flex flex-col gap-4">
            <CuerpoQuitar cuenta={cuenta} />
          </div>
        </div>
      </section>
    </>
  );
}
