/**
 * Eliminar sorteo en Next.js ([004] HU-09, AC-9.2, AC-9.3, AC-9.7, R-27): el mismo contenido que
 * `templates/resultados/admin/eliminar.html`, con `GET /api/v1/admin/sorteos/{numero}/eliminar/`.
 * La confirmación no modifica nada (NFR-010); el envío va a la Server Action `eliminarSorteo`.
 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { BackLink } from "@/components/back-link";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { InsigniaRevision } from "@/components/insignia-revision";
import { RutaNavegacion } from "@/components/ruta-navegacion";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";
import { rutaVolver } from "@/lib/volver";

import { eliminarSorteo } from "../../acciones-ampliacion";

type Eliminacion = components["schemas"]["EliminacionSorteoDTO"];

type Props = {
  params: Promise<{ numero: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: msg("eliminar.titulo", { numero: (await params).numero }) };
}

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[0] : valor) ?? "";
}

export default async function EliminarSorteo({ params, searchParams }: Props) {
  const numero = Number((await params).numero) || 0;
  const sp = await searchParams;
  const volver = rutaVolver(uno(sp.volver));
  const error = uno(sp.error);
  const { response, datos } = await llamarApi("GET", `/api/v1/admin/sorteos/${numero}/eliminar/`);
  if (response.status === 404) notFound();
  await verificarRespuesta(response);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  const d = datos as Eliminacion;
  const errorNumero = error === "numero" ? msg("eliminar.numero_no_coincide") : "";

  return (
    <>
      <RutaNavegacion
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: volver },
          { texto: `${msg("eliminar.accion")} ${msg("rot.numero_sorteo", { numero })}` },
        ]}
      />
      <BackLink href={volver} texto={msg("listado.volver")} />
      <h1>{msg("eliminar.titulo", { numero })}</h1>
      {error === "en_uso" && (
        <Callout variante="danger" rol="alert" texto={msg("eliminar.en_uso")} className="my-3" />
      )}
      <dl className="my-3 flex flex-wrap gap-x-6 gap-y-2">
        <div>
          <dt className="text-sm text-muted-foreground">{msg("rot.fecha_del_sorteo")}</dt>
          <dd className="cifras m-0 font-medium">{fecha(d.fecha)}</dd>
        </div>
        <div>
          <dt className="text-sm text-muted-foreground">{msg("rot.estado")}</dt>
          <dd className="m-0 font-medium">{d.completitud_texto}</dd>
        </div>
        <div>
          <dt className="text-sm text-muted-foreground">{msg("listado.col_revision")}</dt>
          <dd className="m-0">
            <InsigniaRevision revision={d.revision} />
          </dd>
        </div>
      </dl>
      <h2 className="text-lg font-semibold">{msg("eliminar.se_elimina")}</h2>
      <ul className="mb-4 flex flex-col gap-1 pl-5" data-se-elimina="">
        <li>{msg("eliminar.versiones")}</li>
        <li>
          {d.jugadas ? msg("eliminar.jugadas", { n: d.jugadas }) : msg("eliminar.sin_jugadas")}
        </li>
      </ul>
      <Callout variante="danger" texto={msg("eliminar.irreversible")} className="my-3" />
      {d.publicado && (
        <Callout variante="warning" texto={msg("eliminar.publicado")} className="my-3" />
      )}
      <form action={eliminarSorteo.bind(null, numero)} className="mt-4 flex flex-col gap-3">
        <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
        <input type="hidden" name="volver" value={volver} />
        {d.requiere_numero && (
          <div
            className={cn("campo flex max-w-xs flex-col gap-1.5", errorNumero && "campo--error")}
            data-campo="numero_confirmado"
          >
            <label htmlFor="numero_confirmado" className="font-medium">
              {msg("eliminar.escribir_numero")}
            </label>
            <input
              type="text"
              inputMode="numeric"
              autoComplete="off"
              id="numero_confirmado"
              name="numero_confirmado"
              className="min-h-control rounded-control border border-border-input bg-surface px-3 text-foreground"
              aria-invalid={errorNumero ? "true" : undefined}
              aria-describedby={errorNumero ? "numero_confirmado_error" : undefined}
            />
            {errorNumero && (
              <p
                className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
                id="numero_confirmado_error"
              >
                <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
                <span>{errorNumero}</span>
              </p>
            )}
          </div>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <BotonEnviar variante="destructivo" textoTrabajando={msg("form.trabajando_eliminar")}>
            <Icono nombre="trash-2" />
            <span>{msg("eliminar.accion")}</span>
          </BotonEnviar>
          <Link href={volver}>{msg("rot.cancelar")}</Link>
        </div>
      </form>
    </>
  );
}
