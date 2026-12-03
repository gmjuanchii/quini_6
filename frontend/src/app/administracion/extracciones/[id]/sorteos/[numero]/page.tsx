/**
 * Sorteo extraído en Next.js ([002] AC-2.x; [003] FR-041): el mismo contenido que
 * `templates/extracciones/sorteo.html`, con `GET /api/v1/extracciones/{id}/sorteos/{numero}/`.
 * Cada dato con su estado explícito (`Dato` de [002]: un dato desconocido nunca se muestra como 0)
 * y su marca de cálculo cuando lo calculó el sistema. [005] T110: patrón Detalle, una tabla de
 * premios por modalidad (categorías en filas) y las diferencias de cada dato debajo de la tabla.
 */
import type { Metadata } from "next";

import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { Fragment } from "react";

import { Callout } from "@/components/callout";
import { PageHeader } from "@/components/page-header";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { Insignia, insigniaDeClase } from "@/components/status-badge";
import { columna } from "@/components/ui/variantes";
import { dosDigitos, fecha, fechaHora, pesos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";

import { claseEstadoSorteo } from "../../../_componentes/estado-sorteo";

type Dato = components["schemas"]["Dato"];
type Consolidado = components["schemas"]["DatoConsolidado"];
type Diferencia = components["schemas"]["Diferencia"];

type Props = { params: Promise<{ id: string; numero: string }> };

/** Clases del resultado de cada fuente (`extracciones/consultas.py :: _CLASE_RESULTADO`). */
const CLASE_RESULTADO: Record<string, string> = {
  Obtenido: "estado--con-premio",
  "Fuera de cobertura": "estado--sin-premio",
  "No requerida": "estado--sin-premio",
  Incompleto: "estado--pendiente",
};

async function obtener(id: string, numero: string) {
  const api = await apiServidor();
  const [sorteo, extraccion] = await Promise.all([
    api.GET("/api/v1/extracciones/{id}/sorteos/{numero}/", {
      params: { path: { id: Number(id) || 0, numero: Number(numero) || 0 } },
    }),
    api.GET("/api/v1/extracciones/{id}/", { params: { path: { id: Number(id) || 0 } } }),
  ]);
  await verificarRespuesta(sorteo.response);
  if (!sorteo.data || !extraccion.data) throw new Error("La API de extracciones no respondió");
  return { s: sorteo.data, e: extraccion.data };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { numero } = await params;
  return { title: msg("rot.sorteo_numero", { numero }) };
}

/** `templates/extracciones/_dato.html`: el valor con el formato es-AR de su tipo. */
function ValorDato({ d }: { d: Dato }) {
  if (d.estado !== "valor") return <>{d.texto}</>;
  const v = d.valor;
  if (d.tipo === "importe" && typeof v === "string") return <>{pesos(v)}</>;
  if (d.tipo === "fecha" && typeof v === "string") return <>{fecha(v)}</>;
  if (d.tipo === "numeros" && Array.isArray(v))
    return <>{v.map((n) => dosDigitos(n)).join(", ")}</>;
  return <>{String(v)}</>;
}

function SinCorroborar({ d }: { d: Consolidado }) {
  return d.sin_corroborar ? (
    <Insignia {...insigniaDeClase(msg("dato.sin_corroborar"), "estado--warning")} />
  ) : null;
}

/** `templates/extracciones/_diferencia.html` ([005] T110): debajo de la tabla, no en una celda. */
function Diferencia({
  titulo,
  diferencia,
  variante,
}: {
  titulo: string;
  diferencia: Diferencia | null | undefined;
  variante: "danger" | "info";
}) {
  if (!diferencia) return null;
  return (
    <Callout variante={variante} data-diferencia="">
      <p className="m-0">
        <strong>{titulo}</strong>
      </p>
      <ul className="m-0">
        {diferencia.valores.map((v) => (
          <li key={v.fuente}>
            <ValorDato d={v.valor} /> ({v.fuente})
          </li>
        ))}
      </ul>
    </Callout>
  );
}

const MARCO =
  "overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent";
const tipoColumna = (i: number) => columna({ tipo: i === 0 ? "texto" : "cifra" });

export default async function SorteoExtraido({ params }: Props) {
  const { id, numero } = await params;
  const { s, e } = await obtener(id, numero);
  const marcas: [boolean, string, string][] = [
    [s.combina_fuentes, msg("sorteo.combina"), "estado--info"],
    [s.sin_corroborar, msg("dato.sin_corroborar"), "estado--warning"],
    [s.reglas_no_verificadas, msg("sorteo.reglas_no_verificadas"), "estado--warning"],
  ];
  const activas = marcas.filter(([activa]) => activa);

  // [005] HU-06, T110 (AC-6.5, ui/patrones.md § 3.2), como templates/extracciones/sorteo.html.
  return (
    <>
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
          { texto: msg("rot.adm_extraccion"), href: "/administracion/extracciones/" },
          {
            texto: msg("ext.titulo_detalle", { fecha_hora: fechaHora(e.iniciada_en) }),
            href: `/administracion/extracciones/${e.id}/`,
          },
          { texto: msg("rot.sorteo_numero", { numero: s.numero }) },
        ]}
        insignia={<Insignia {...insigniaDeClase(s.estado_texto, claseEstadoSorteo(s.estado))} />}
        datos={[{ rotulo: msg("ext.col_fecha"), valor: <ValorDato d={s.fecha} /> }]}
      />
      {activas.length > 0 || s.fecha.sin_corroborar ? (
        <p className="m-0 flex flex-wrap items-center gap-2" data-marcas-sorteo="">
          <SinCorroborar d={s.fecha} />
          {activas.map(([, texto, clase]) => (
            <Insignia key={texto} {...insigniaDeClase(texto, clase)} />
          ))}
        </p>
      ) : null}
      <Diferencia
        titulo={`${msg("ext.col_fecha")}: ${s.fecha.discrepancia?.tipo ?? ""}`}
        diferencia={s.fecha.discrepancia}
        variante="danger"
      />
      {s.motivos.length > 0 ? <p className="m-0">{s.motivos.join("; ")}</p> : null}

      <SeccionDetalle id="fuentes-consultadas" titulo={msg("rot.fuentes_consultadas")}>
        {s.fuentes.length > 0 ? (
          <div className={MARCO}>
            <table className="apilable">
              <caption className="visualmente-oculto">{msg("rot.caption_fuentes_sorteo")}</caption>
              <thead>
                <tr>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("rot.fuente")}
                  </th>
                  <th scope="col" className={columna({ tipo: "estado" })}>
                    {msg("rot.resultado")}
                  </th>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("rot.direccion_consultada")}
                  </th>
                  <th scope="col" className={columna({ tipo: "fecha" })}>
                    {msg("rot.fecha_y_hora")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {s.fuentes.map((f) => (
                  <tr key={f.nombre}>
                    <th
                      scope="row"
                      data-rotulo={msg("rot.fuente")}
                      className={columna({ tipo: "texto", className: "font-semibold" })}
                    >
                      {f.nombre}
                    </th>
                    <td data-rotulo={msg("rot.resultado")} className={columna({ tipo: "estado" })}>
                      <span className="flex flex-col items-start gap-1">
                        <Insignia
                          {...insigniaDeClase(
                            f.resultado,
                            CLASE_RESULTADO[f.resultado] ?? "estado--revision",
                          )}
                        />
                        {f.observaciones.length > 0 ? (
                          <span className="text-sm text-muted-foreground">
                            {f.observaciones.join("; ")}
                          </span>
                        ) : null}
                      </span>
                    </td>
                    <td
                      data-rotulo={msg("rot.direccion_consultada")}
                      className={columna({ tipo: "texto" })}
                    >
                      {f.url ? (
                        <a
                          className="contenido-usuario"
                          href={f.url}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {f.url}
                        </a>
                      ) : (
                        msg("dato.no_corresponde")
                      )}
                    </td>
                    <td
                      data-rotulo={msg("rot.fecha_y_hora")}
                      className={columna({ tipo: "fecha" })}
                    >
                      {f.consultado_en ? fechaHora(f.consultado_en) : msg("dato.no_corresponde")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
      </SeccionDetalle>

      {s.modalidades.map((m, i) => (
        <SeccionDetalle key={m.nombre} id={`modalidad-${i + 1}`} titulo={m.nombre} sinTraducir>
          {!m.informada ? (
            <Callout variante="warning" texto={msg("modalidad.no_informada")} />
          ) : (
            <>
              <p className="m-0 flex flex-wrap items-center gap-2">
                <span>
                  {msg("rot.numeros")}: <ValorDato d={m.numeros} />
                </span>
                {m.numeros.calculo ? (
                  <span className="text-sm text-muted-foreground">
                    ({msg("rot.calculado", { calculo: m.numeros.calculo })})
                  </span>
                ) : null}
                <SinCorroborar d={m.numeros} />
              </p>
              <Diferencia
                titulo={`${msg("rot.numeros")}: ${m.numeros.discrepancia?.tipo ?? ""}`}
                diferencia={m.numeros.discrepancia}
                variante="danger"
              />
              {m.categorias.length > 0 ? (
                <>
                  <div className={MARCO}>
                    <table className="apilable" data-premios="">
                      <caption className="visualmente-oculto">{m.nombre}</caption>
                      <thead>
                        <tr>
                          <th scope="col" className={columna({ tipo: "texto" })}>
                            {msg("rot.adm_categoria")}
                          </th>
                          {(m.categorias[0]?.datos ?? []).map((d, j) => (
                            <th key={d.rotulo} scope="col" className={tipoColumna(j)}>
                              {d.rotulo}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {m.categorias.map((c) => (
                          <tr key={c.nombre}>
                            <th
                              scope="row"
                              data-rotulo={msg("rot.adm_categoria")}
                              className={columna({ tipo: "texto", className: "font-semibold" })}
                            >
                              <span className="flex flex-col">
                                <span>{c.nombre}</span>
                                <span className="text-sm font-normal text-muted-foreground">
                                  {c.estado_pozo}
                                </span>
                              </span>
                            </th>
                            {c.datos.map((d, j) => (
                              <td key={d.rotulo} data-rotulo={d.rotulo} className={tipoColumna(j)}>
                                <span className="inline-flex flex-wrap items-center gap-2 md:justify-end">
                                  <ValorDato d={d} />
                                  <SinCorroborar d={d} />
                                </span>
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  {m.categorias.flatMap((c) =>
                    c.datos.map((d) => (
                      <Fragment key={`${c.nombre}-${d.rotulo}`}>
                        <Diferencia
                          titulo={`${c.nombre} · ${d.rotulo}: ${d.discrepancia?.tipo ?? ""}`}
                          diferencia={d.discrepancia}
                          variante="danger"
                        />
                        <Diferencia
                          titulo={`${c.nombre} · ${d.rotulo}: ${d.diferencia_tolerada?.tipo ?? ""}`}
                          diferencia={d.diferencia_tolerada}
                          variante="info"
                        />
                      </Fragment>
                    )),
                  )}
                </>
              ) : null}
            </>
          )}
        </SeccionDetalle>
      ))}

      {s.observaciones.length > 0 ? (
        <SeccionDetalle id="observaciones" titulo={msg("rot.observaciones")}>
          <ul className="m-0 list-none divide-y divide-border p-0 [&>li]:py-3">
            {s.observaciones.map((o, i) => (
              <li key={i}>
                {o.fuente ? <>{o.fuente}: </> : null}
                {o.texto}
              </li>
            ))}
          </ul>
        </SeccionDetalle>
      ) : null}
    </>
  );
}
