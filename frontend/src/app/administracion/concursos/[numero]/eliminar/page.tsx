/**
 * Eliminar sorteo en Next.js ([004] HU-09, AC-9.2, AC-9.3, AC-9.7, R-27; [005] HU-03, T068): el
 * mismo contenido que `templates/resultados/admin/eliminar.html`, con
 * `GET /api/v1/admin/sorteos/{numero}/eliminar/`: ruta hasta el sorteo, "Volver" a su panel y la
 * Confirmacion con el campo del número ([004] RN-24). La confirmación no modifica nada (NFR-010);
 * el envío va a la Server Action `eliminarSorteo`.
 */
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { Callout } from "@/components/callout";
import { Confirmacion } from "@/components/confirmacion";
import { Icono } from "@/components/icono";
import { PageHeader } from "@/components/page-header";
import { InsigniaRevision } from "@/components/status-badge";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fecha } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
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
  const panel = `/administracion/concursos/${numero}/`;

  return (
    <>
      <PageHeader
        conTitulo={false}
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: volver },
          { texto: msg("rot.sorteo_numero", { numero }), href: panel },
          { texto: msg("eliminar.ruta", { numero }) }, // [005] AC-1.3: la misma clave que Django
        ]}
      />
      <Confirmacion
        titulo={msg("eliminar.titulo", { numero })}
        datos={[
          { rotulo: msg("rot.fecha_del_sorteo"), valor: fecha(d.fecha) },
          { rotulo: msg("rot.estado"), valor: d.completitud_texto },
          {
            rotulo: msg("listado.col_revision"),
            valor: <InsigniaRevision revision={d.revision} />,
          },
        ]}
        consecuencia={{
          variante: "danger",
          texto: msg("eliminar.irreversible"),
          detalle: msg("eliminar.se_elimina"),
          lista: [
            msg("eliminar.versiones"),
            d.jugadas ? msgCantidad("eliminar.jugadas", d.jugadas) : msg("eliminar.sin_jugadas"),
          ],
        }}
        accion={{
          texto: msg("eliminar.accion"),
          variante: "destructivo",
          icono: "trash-2",
          trabajando: msg("form.trabajando_eliminar"),
        }}
        cancelar={panel}
        accionFormulario={eliminarSorteo.bind(null, numero)}
      >
        <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
        <input type="hidden" name="volver" value={volver} />
        {error === "en_uso" ? (
          <Callout variante="danger" rol="alert" texto={msg("eliminar.en_uso")} />
        ) : null}
        {d.publicado ? <Callout variante="warning" texto={msg("eliminar.publicado")} /> : null}
        {d.requiere_numero ? (
          <div
            className={cn("campo flex flex-col gap-1.5", errorNumero && "campo--error")}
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
              className="min-h-control max-w-xs rounded-control border border-border-input bg-surface px-3 text-foreground"
              aria-invalid={errorNumero ? "true" : undefined}
              aria-describedby={errorNumero ? "numero_confirmado_error" : undefined}
            />
            {errorNumero ? (
              <p
                className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
                id="numero_confirmado_error"
              >
                <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
                <span>{errorNumero}</span>
              </p>
            ) : null}
          </div>
        ) : null}
      </Confirmacion>
    </>
  );
}
