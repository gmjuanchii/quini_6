/**
 * Eliminar sorteos en Next.js ([004] HU-10, D-25, AC-10.3 a AC-10.8): el mismo contenido que
 * `templates/resultados/admin/eliminacion_lote.html` en sus tres estados, con
 * `GET /api/v1/admin/sorteos/eliminaciones/{id}/`. Vencida o de otra sesión → 404, como Django.
 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { PageHeader } from "@/components/page-header";
import { SorteosEliminacion, type EliminacionLote } from "@/components/sorteos-eliminacion";
import { accionesFormulario, boton } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { msg, msgCantidad } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import { confirmarEliminacion } from "../../acciones-ampliacion";
import { RefrescoEliminacion } from "../_componentes/refresco-eliminacion";

export const metadata: Metadata = { title: msg("elim_lote.titulo") };

type Props = {
  params: Promise<{ id: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

export default async function Eliminacion({ params, searchParams }: Props) {
  const id = Number((await params).id) || 0;
  const sp = await searchParams;
  const pagina = typeof sp.pagina === "string" ? `?pagina=${encodeURIComponent(sp.pagina)}` : "";
  const { response, datos } = await llamarApi(
    "GET",
    `/api/v1/admin/sorteos/eliminaciones/${id}/${pagina}`,
  );
  if (response.status === 404) notFound();
  await verificarRespuesta(response);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  const lote = datos as EliminacionLote;
  const enCurso = lote.estado === "EN_CURSO";

  return (
    <>
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: lote.volver },
          { texto: msg("elim_lote.titulo") },
        ]}
      />
      {lote.estado === "PREPARADA" ? (
        <>
          <Callout variante="info" texto={msg("elim_lote.nada_eliminado")} />
          {lote.conteos.eliminar > 0 && (
            // Const. IX (excepción v1.3.0): informa el efecto y que no se puede deshacer.
            <Callout variante="danger" texto={msg("eliminar.irreversible")}>
              <p>{msg("elim_lote.se_elimina")}</p>
            </Callout>
          )}
          <SorteosEliminacion lote={lote} />
          {lote.conteos.eliminar > 0 ? (
            <form action={confirmarEliminacion.bind(null, lote.id)} className="flex flex-col gap-3">
              <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
              {sp.error === "ninguno" && (
                <Callout variante="danger" rol="alert" texto={msg("elim_lote.ninguno")} />
              )}
              {/* [005] RN-02: "Cancelar" secundario, a la izquierda de la acción. */}
              <div className={accionesFormulario()}>
                <Link
                  href={lote.volver}
                  data-variante="secundario"
                  data-cancelar=""
                  className={boton({ variante: "secundario" })}
                >
                  {msg("rot.cancelar")}
                </Link>
                <BotonEnviar
                  variante="destructivo"
                  icono="trash-2"
                  textoTrabajando={msg("form.trabajando_eliminar")}
                >
                  {msgCantidad("elim_lote.accion", lote.conteos.eliminar)}
                </BotonEnviar>
              </div>
            </form>
          ) : (
            <Callout variante="warning" texto={msg("elim_lote.ninguno")} />
          )}
        </>
      ) : (
        <div
          id="avance-eliminacion"
          className="flex flex-col gap-4"
          data-en-curso={enCurso ? "1" : undefined}
        >
          {enCurso && <RefrescoEliminacion id={lote.id} procesados={lote.avance.procesados} />}
          <div
            className={cn(
              "flex min-h-20 flex-col gap-2 rounded-card border-l-4 bg-surface p-4 shadow-1",
              enCurso ? "border-primary" : "border-border",
            )}
            role="status"
            aria-live="polite"
          >
            <p className="m-0 flex items-center gap-2 font-semibold">
              <Icono
                nombre={enCurso ? "loader-circle" : "circle-check"}
                className={cn("size-4 shrink-0", enCurso && "motion-safe:animate-spin")}
              />
              <span>{lote.estado_texto}</span>
            </p>
            <p id="avance-eliminacion-texto" className="m-0">
              {msgCantidad("elim_lote.avance", lote.avance.total, {
                procesados: lote.avance.procesados,
                total: lote.avance.total,
              })}
            </p>
            <progress
              className="barra-avance h-3 w-full accent-primary"
              value={lote.avance.procesados}
              max={lote.avance.total}
              aria-labelledby="avance-eliminacion-texto"
            >
              {lote.avance.procesados}
            </progress>
            {lote.resultado && (
              <p className="m-0 font-medium" data-resultado-eliminacion="">
                {msg("elim_lote.terminado", {
                  eliminados: lote.resultado.eliminados,
                  fuera: lote.resultado.fuera,
                })}
              </p>
            )}
          </div>
          {lote.estado === "TERMINADA" && <SorteosEliminacion lote={lote} />}
        </div>
      )}
    </>
  );
}
