/**
 * Historial de cambios de un sorteo en Next.js ([001] US7; [003] FR-041, pantalla 6): el mismo
 * contenido que `templates/resultados/admin/historial.html` ([005] T111: PageHeader, tipos de
 * columna y el estado vacío común).
 */
import type { Metadata } from "next";
import type { ReactNode } from "react";
import { notFound } from "next/navigation";

import type { components } from "@/api/esquema";
import { EmptyState } from "@/components/empty-state";
import { PageHeader } from "@/components/page-header";
import { columna } from "@/components/ui/variantes";
import { fechaHora } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

import { BASE, leerAdmin } from "../../_componentes/comunes";

type Cambio = components["schemas"]["CambioRegistrado"];

export const metadata: Metadata = { title: msg("rot.adm_ver_historial") };

export default async function Historial({ params }: { params: Promise<{ numero: string }> }) {
  const numero = Number((await params).numero) || 0;
  const cambios = await leerAdmin<Cambio[]>(`/${numero}/historial/`);
  if (!cambios) notFound();
  const columnas: [string, (c: Cambio) => ReactNode][] = [
    [msg("rot.fecha_y_hora"), (c) => fechaHora(c.momento)],
    [
      msg("rot.adm_accion"),
      // [004] AC-5.1, AC-5.2: el archivo y la versión del contrato de los cambios desde un archivo.
      (c) => (
        <>
          {c.accion}
          {c.origen && (
            <p className="m-0 text-sm text-muted-foreground" data-origen-cambio="">
              {msg("carga.origen_archivo")}:{" "}
              <span className="contenido-usuario">{c.origen.archivo}</span>
              {" · "}
              {msg("carga.origen_version")}: {c.origen.version_contrato}
            </p>
          )}
        </>
      ),
    ],
    [msg("rot.adm_modalidad_bloque"), (c) => c.modalidad_y_bloque],
    [msg("rot.adm_valor_anterior"), (c) => c.valor_anterior],
    [msg("rot.adm_valor_nuevo"), (c) => c.valor_nuevo],
    [msg("rot.adm_autor"), (c) => <span className="contenido-usuario">{c.autor}</span>],
    [msg("rot.adm_motivo"), (c) => <span className="contenido-usuario">{c.motivo}</span>],
    [msg("rot.fuente"), (c) => c.fuente],
  ];
  // [005] T111, AC-6.9 (ui/patrones.md § 3.2 y § 4.6), como historial.html.
  return (
    <>
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
          { texto: msg("rot.sorteo_numero", { numero }), href: `${BASE}/${numero}/` },
          { texto: msg("rot.adm_historial_titulo", { numero }) },
        ]}
      />
      {cambios.length > 0 ? (
        <div className="overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent">
          <table className="apilable">
            <caption className="visualmente-oculto">{msg("rot.adm_historial_caption")}</caption>
            <thead>
              <tr>
                {columnas.map(([t], j) => (
                  <th
                    key={t}
                    scope="col"
                    className={columna({ tipo: j === 0 ? "fecha" : "texto" })}
                  >
                    {t}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {cambios.map((c, i) => (
                <tr key={i}>
                  {columnas.map(([t, valor], j) => (
                    <td
                      key={t}
                      data-rotulo={t}
                      className={columna({ tipo: j === 0 ? "fecha" : "texto" })}
                    >
                      {valor(c)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        // [005] AC-6.9: el estado vacío común.
        <EmptyState icono="circle-dashed" titulo={msg("rot.adm_sin_cambios")} />
      )}
    </>
  );
}
