/**
 * Publicar sorteos filtrados en Next.js ([004] HU-08, AC-8.2 a AC-8.5, AC-8.8, AC-8.10, R-27): el
 * mismo contenido que `templates/resultados/admin/publicacion_lote.html` en sus tres estados, con
 * `GET /api/v1/admin/sorteos/publicaciones/{id}/`. Vencido o de otra sesión → 404, como Django.
 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import { BackLink } from "@/components/back-link";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { ResumenLote, type PublicacionLote } from "@/components/resumen-lote";
import { RutaNavegacion } from "@/components/ruta-navegacion";
import { boton } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import { confirmarLote } from "../../acciones-ampliacion";
import { RefrescoLote } from "../_componentes/refresco-lote";

export const metadata: Metadata = { title: msg("lote.publicar_filtrados") };

type Props = {
  params: Promise<{ id: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

export default async function Publicacion({ params, searchParams }: Props) {
  const id = Number((await params).id) || 0;
  const error = (await searchParams).error;
  const { response, datos } = await llamarApi("GET", `/api/v1/admin/sorteos/publicaciones/${id}/`);
  if (response.status === 404) notFound();
  await verificarRespuesta(response);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  const lote = datos as PublicacionLote;
  const enCurso = lote.estado === "EN_CURSO";
  const errorCotejo = error === "cotejo" ? msg("admin.falta_cotejo") : "";

  return (
    <>
      <RutaNavegacion
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: lote.volver },
          { texto: msg("lote.publicar_filtrados") },
        ]}
      />
      <BackLink href={lote.volver} texto={msg("listado.volver")} />
      <h1>{msg("lote.publicar_filtrados")}</h1>
      {lote.filtros.resumen_texto && (
        <p className="text-muted-foreground" data-resumen-filtros="">
          {lote.filtros.resumen_texto}
        </p>
      )}
      {lote.estado === "PREPARADA" ? (
        <>
          <Callout variante="info" texto={msg("lote.nada_publicado")} />
          {lote.sin_filtros && (
            <Callout
              variante="warning"
              className="my-3"
              texto={msg("lote.sin_filtros", { n: lote.conteos.sorteos })}
            />
          )}
          <div className="my-4">
            <ResumenLote lote={lote} />
          </div>
          {lote.conteos.bloques > 0 ? (
            <form action={confirmarLote.bind(null, lote.id)} className="flex flex-col gap-3">
              <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
              {error === "ninguno" && (
                <Callout variante="danger" rol="alert" texto={msg("lote.ninguno")} />
              )}
              {lote.conteos.con_advertencias > 0 && (
                <div className="campo flex flex-col gap-1">
                  <label className="casilla">
                    <input
                      type="checkbox"
                      name="advertencias"
                      id="lote-advertencias"
                      aria-describedby="lote-advertencias-ayuda"
                    />{" "}
                    {msg("lote.confirmo_advertencias")}
                  </label>
                  <p className="ayuda text-sm text-muted-foreground" id="lote-advertencias-ayuda">
                    {msg("lote.sin_confirmar_ayuda", { n: lote.publicables_sin_advertencias })}
                  </p>
                </div>
              )}
              <div className={cn("campo flex flex-col gap-1", errorCotejo && "campo--error")}>
                <label className="casilla">
                  <input
                    type="checkbox"
                    name="cotejo"
                    id="lote-cotejo"
                    aria-invalid={errorCotejo ? "true" : undefined}
                    aria-describedby={errorCotejo ? "lote-cotejo_error" : undefined}
                  />{" "}
                  {msg("lote.confirmo_cotejo")}
                </label>
                {errorCotejo && (
                  <p
                    className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
                    id="lote-cotejo_error"
                  >
                    <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
                    <span>{errorCotejo}</span>
                  </p>
                )}
              </div>
              <div className="my-3 flex flex-wrap items-center gap-3">
                <BotonEnviar textoTrabajando={msg("form.trabajando_publicar")}>
                  {msg("lote.publicar_n", { n: lote.conteos.bloques })}
                </BotonEnviar>
                <Link href={lote.volver}>{msg("rot.cancelar")}</Link>
              </div>
            </form>
          ) : (
            <Callout variante="warning" texto={msg("lote.ninguno")} />
          )}
        </>
      ) : (
        <div
          id="avance-lote"
          className="flex flex-col gap-4"
          data-en-curso={enCurso ? "1" : undefined}
        >
          {enCurso && <RefrescoLote id={lote.id} procesados={lote.avance.procesados} />}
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
            <p id="avance-lote-texto" className="m-0">
              {msg("lote.avance", {
                procesados: lote.avance.procesados,
                total: lote.avance.total,
              })}
            </p>
            <progress
              className="barra-avance h-3 w-full accent-primary"
              value={lote.avance.procesados}
              max={lote.avance.total}
              aria-labelledby="avance-lote-texto"
            >
              {lote.avance.procesados}
            </progress>
            {lote.resultado && (
              <p className="m-0 font-medium" data-resultado-lote="">
                {msg("lote.terminado", {
                  publicados: lote.resultado.publicados,
                  sorteos: lote.resultado.sorteos_publicados,
                  fuera: lote.resultado.fuera,
                })}
              </p>
            )}
          </div>
          {lote.estado === "TERMINADA" && <ResumenLote lote={lote} />}
          <p className="mt-4">
            <Link className={boton({ variante: "secundario" })} href={lote.volver}>
              {msg("listado.volver")}
            </Link>
          </p>
        </div>
      )}
    </>
  );
}
