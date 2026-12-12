/**
 * Detalle de una extracción en Next.js ([002] AC-1.7 a AC-1.10; [003] AC-1.2, AC-1.5, AC-3.4,
 * FR-041): el mismo contenido que `templates/extracciones/extraccion.html`, con
 * `GET /api/v1/extracciones/{id}/`. Sin scripts, "Descargar CSV" y "Eliminar" son un enlace y un
 * formulario comunes (componentes.md § 4). [005] HU-06, T109 (AC-6.4, AC-6.8, ui/patrones.md
 * § 3.2): PageHeader con h1 = último nivel y la etiqueta al lado, el aviso con su misma severidad,
 * el resumen en ListaDatos y las secciones con tablas (sin listas anidadas en las celdas).
 */
import type { Metadata } from "next";
import Link from "next/link";

import { apiServidor } from "@/api/servidor";
import { Callout, type VarianteCallout } from "@/components/callout";
import { EmptyState } from "@/components/empty-state";
import { Icono } from "@/components/icono";
import { ListaDatos } from "@/components/lista-datos";
import { PageHeader } from "@/components/page-header";
import { ProgressPanel } from "@/components/progress-panel";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { Insignia, insigniaDeClase, StatusBadge } from "@/components/status-badge";
import { boton, columna } from "@/components/ui/variantes";
import { fecha, fechaHora } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import { claseEstadoSorteo } from "../_componentes/estado-sorteo";

const BASE = "/administracion/extracciones/";
const MARCO =
  "overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent";

type Props = { params: Promise<{ id: string }> };

async function obtener(id: string) {
  const api = await apiServidor();
  const respuesta = await api.GET("/api/v1/extracciones/{id}/", {
    params: { path: { id: Number(id) || 0 } },
  });
  await verificarRespuesta(respuesta.response);
  if (!respuesta.data) throw new Error("La API de extracciones no respondió");
  return respuesta.data;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const api = await apiServidor();
  const { data } = await api.GET("/api/v1/extracciones/{id}/", {
    params: { path: { id: Number(id) || 0 } },
  });
  return {
    title: data
      ? msg("ext.titulo_detalle", { fecha_hora: fechaHora(data.iniciada_en) })
      : msg("ext.titulo"),
  };
}

export default async function DetalleExtraccion({ params }: Props) {
  const { id } = await params;
  const e = await obtener(id);
  const r = e.resumen;
  const sinSorteos = e.etiqueta.valor === "sin_sorteos";
  const cobertura = r?.cobertura_desde;
  // [005] AC-6.8: "Sin sorteos" (neutral) se informa; las demás, con la severidad de la etiqueta.
  const varianteAviso: VarianteCallout =
    e.etiqueta.variante === "neutral" ? "info" : e.etiqueta.variante;
  const avisoCobertura = cobertura ? (
    <Callout variante="warning" texto={msg("ext.sin_cobertura", { fecha: fecha(cobertura) })} />
  ) : null;

  return (
    <>
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
          { texto: msg("rot.adm_extraccion"), href: BASE },
          { texto: msg("ext.titulo_detalle", { fecha_hora: fechaHora(e.iniciada_en) }) },
        ]}
        insignia={<StatusBadge etiqueta={e.etiqueta} id="encabezado" />}
        acciones={
          e.url_csv ? (
            <a
              data-variante="principal"
              className={cn(boton({ variante: "principal" }), "w-full md:w-auto")}
              href={e.url_csv}
              download
            >
              <span>{msg("ext.boton_descargar")}</span>
            </a>
          ) : undefined
        }
      />
      <p className="m-0 mb-4 text-muted-foreground">{e.etiqueta.explicacion}</p>
      {e.ninguna_fuente ? <Callout variante="danger" texto={msg("ext.ninguna_fuente")} /> : null}

      {e.en_curso ? (
        <ProgressPanel
          id={e.id}
          inicial={e.avance}
          periodo={msg("rot.periodo_consultado_valor", {
            desde: fecha(e.desde),
            hasta: fecha(e.hasta),
          })}
        />
      ) : sinSorteos ? (
        <>
          <EmptyState icono="circle-dashed" titulo={msg("ext.sin_sorteos")} />
          {avisoCobertura}
        </>
      ) : (
        <>
          <Callout variante={varianteAviso} texto={e.estado_texto} />
          {avisoCobertura}
          {r && r.huecos.length > 0 ? (
            <Callout variante="warning" texto={msg("ext.huecos", { lista: r.huecos.join(", ") })} />
          ) : null}
          {r ? (
            <>
              <ListaDatos
                datos={[
                  {
                    rotulo: msg("rot.periodo_consultado"),
                    valor: msg("rot.periodo_rango", {
                      desde: fecha(e.desde),
                      hasta: fecha(e.hasta),
                    }),
                  },
                  { rotulo: msg("rot.sorteos_identificados"), valor: r.identificados },
                  { rotulo: msg("rot.recuperados"), valor: r.recuperados },
                  { rotulo: msg("rot.recuperados_parcialmente"), valor: r.parciales },
                  { rotulo: msg("sorteo.inconsistencias"), valor: r.inconsistencias },
                  { rotulo: msg("rot.no_recuperados"), valor: r.no_recuperados },
                ]}
              />

              <SeccionDetalle id="fuentes-utilizadas" titulo={msg("rot.fuentes_utilizadas")}>
                <div className={MARCO}>
                  <table className="apilable">
                    <caption className="visualmente-oculto">
                      {msg("rot.fuentes_utilizadas")}
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col" className={columna({ tipo: "texto" })}>
                          {msg("rot.fuente")}
                        </th>
                        <th scope="col" className={columna({ tipo: "cifra" })}>
                          {msg("rot.sorteos_aportados")}
                        </th>
                        <th scope="col" className={columna({ tipo: "texto" })}>
                          {msg("rot.intentos_fallidos")}
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {r.fuentes.map((f) => (
                        <tr key={f.fuente || f.nombre}>
                          <th
                            scope="row"
                            data-rotulo={msg("rot.fuente")}
                            className={columna({ tipo: "texto", className: "font-semibold" })}
                          >
                            <span className="inline-flex flex-wrap items-center gap-2">
                              <span>{f.nombre}</span>
                              {f.requiere_mantenimiento ? (
                                <Insignia
                                  {...insigniaDeClase(
                                    msg("ext.requiere_mantenimiento"),
                                    "estado--danger",
                                  )}
                                />
                              ) : null}
                            </span>
                          </th>
                          <td
                            data-rotulo={msg("rot.sorteos_aportados")}
                            className={columna({ tipo: "cifra" })}
                          >
                            {f.aportados}
                          </td>
                          <td
                            data-rotulo={msg("rot.intentos_fallidos")}
                            className={columna({ tipo: "texto" })}
                          >
                            {f.fallidos.length > 0
                              ? f.fallidos.map((x) => `${x.texto}: ${x.cantidad}`).join("; ")
                              : 0}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </SeccionDetalle>

              {r.a_revisar.length > 0 ? (
                <SeccionDetalle id="sorteos-a-revisar" titulo={msg("rot.sorteos_a_revisar")}>
                  <div className={MARCO}>
                    <table className="apilable">
                      <caption className="visualmente-oculto">
                        {msg("rot.sorteos_a_revisar")}
                      </caption>
                      <thead>
                        <tr>
                          <th scope="col" className={columna({ tipo: "numero" })}>
                            {msg("rot.sorteo")}
                          </th>
                          <th scope="col" className={columna({ tipo: "fecha" })}>
                            {msg("rot.fecha_del_sorteo")}
                          </th>
                          <th scope="col" className={columna({ tipo: "estado" })}>
                            {msg("rot.estado")}
                          </th>
                          <th scope="col" className={columna({ tipo: "texto" })}>
                            {msg("rot.adm_motivo")}
                          </th>
                        </tr>
                      </thead>
                      <tbody>
                        {r.a_revisar.map((s) => (
                          <FilaSorteo key={s.numero} idExtraccion={e.id} s={s}>
                            <td
                              data-rotulo={msg("rot.adm_motivo")}
                              className={columna({ tipo: "texto", className: "break-words" })}
                            >
                              {s.motivos.join("; ")}
                            </td>
                          </FilaSorteo>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </SeccionDetalle>
              ) : null}
            </>
          ) : null}
        </>
      )}

      {e.sorteos.length > 0 ? (
        <SeccionDetalle id="sorteos-extraccion" titulo={msg("rot.sorteos")}>
          {/* [003] HU-09: tabla apilable; [005] AC-5.6: el primer dato (el sorteo) es el enlace. */}
          <div className={MARCO}>
            <table className="apilable">
              <caption className="visualmente-oculto">
                {msg("rot.caption_sorteos_extraccion")}
              </caption>
              <thead>
                <tr>
                  <th scope="col" className={columna({ tipo: "numero" })}>
                    {msg("rot.sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "fecha" })}>
                    {msg("rot.fecha_del_sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "estado" })}>
                    {msg("rot.estado")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {e.sorteos.map((s) => (
                  <FilaSorteo key={s.numero} idExtraccion={e.id} s={s} />
                ))}
              </tbody>
            </table>
          </div>
        </SeccionDetalle>
      ) : null}

      {/* Sin scripts no hay menú ⋮: "Eliminar" también está aquí (componentes.md § 4). */}
      {e.eliminable ? (
        <p className="solo-sin-scripts m-0">
          <Link
            data-variante="destructivo"
            href={`${BASE}${e.id}/eliminar/`}
            className={boton({ variante: "destructivo" })}
          >
            <Icono nombre="trash-2" />
            <span>{msg("ext.eliminar")}</span>
          </Link>
        </p>
      ) : null}
    </>
  );
}

/** Sorteo, fecha y estado de un sorteo de la extracción (las dos tablas de sorteos). */
function FilaSorteo({
  idExtraccion,
  s,
  children,
}: {
  idExtraccion: number;
  s: { numero: number; fecha?: string | null; estado: string; estado_texto: string };
  children?: React.ReactNode;
}) {
  return (
    <tr>
      <td
        data-rotulo={msg("rot.sorteo")}
        className={columna({ tipo: "numero", className: "font-semibold" })}
      >
        <Link href={`${BASE}${idExtraccion}/sorteos/${s.numero}/`}>
          {msg("rot.numero_sorteo", { numero: s.numero })}
        </Link>
      </td>
      <td data-rotulo={msg("rot.fecha_del_sorteo")} className={columna({ tipo: "fecha" })}>
        {s.fecha ? fecha(s.fecha) : msg("intento.no_disponible")}
      </td>
      <td data-rotulo={msg("rot.estado")} className={columna({ tipo: "estado" })}>
        <Insignia {...insigniaDeClase(s.estado_texto, claseEstadoSorteo(s.estado))} />
      </td>
      {children}
    </tr>
  );
}
