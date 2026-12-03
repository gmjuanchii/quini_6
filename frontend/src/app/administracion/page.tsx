/**
 * Entrada de Administración en Next.js ([004] HU-03, FR-001, AC-3.1, FR-027): el mismo contenido que
 * `templates/administracion/inicio.html`, con `GET /api/v1/admin/inicio/` (Next.js presenta el
 * 401/403 de Django; nunca decide permisos).
 */
import type { Metadata } from "next";

import { apiServidor } from "@/api/servidor";
import { PageHeader } from "@/components/page-header";
import { TarjetaOpcion } from "@/components/tarjeta-opcion";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";

export const metadata: Metadata = { title: msg("adm.titulo") };

export default async function Administracion() {
  const api = await apiServidor();
  const respuesta = await api.GET("/api/v1/admin/inicio/");
  await verificarRespuesta(respuesta.response);
  if (!respuesta.data) throw new Error("La API de Administración no respondió");
  return (
    <>
      {/* [005] T135 (RN-08): PageHeader; la entrada es el primer nivel (sin "Volver"). */}
      <PageHeader niveles={[{ texto: msg("adm.titulo") }]} />
      <ul
        className="m-0 grid list-none grid-cols-1 gap-4 p-0 sm:grid-cols-2"
        data-opciones-administracion=""
      >
        {respuesta.data.opciones.map((opcion) => (
          <li key={opcion.clave} className="flex">
            <TarjetaOpcion opcion={opcion} />
          </li>
        ))}
      </ul>
    </>
  );
}
