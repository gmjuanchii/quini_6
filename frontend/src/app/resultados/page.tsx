/**
 * Resultados del Quini 6 en Next.js ([001] US1, RN-25; [003] AC-8.4, FR-026, FR-041, pantalla 4): el
 * mismo contenido que `templates/resultados/index.html`, con `GET /api/v1/sorteos/ultimo/` y
 * `GET /api/v1/sorteos/`. Componente de servidor sin JavaScript propio (R-24); los accesos del
 * estado vacío solo aparecen si Django informa una sesión de administración (RN-06).
 */
import type { Metadata } from "next";
import Link from "next/link";

import { apiServidor } from "@/api/servidor";
import { BarraResultados } from "@/components/barra-resultados";
import { EmptyState } from "@/components/empty-state";
import { Pagination } from "@/components/pagination";
import { Insignia, insigniaDeClase } from "@/components/status-badge";
import { boton } from "@/components/ui/variantes";
import { fecha } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { obtenerSesion } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import {
  Bolillas,
  BusquedaForm,
  insigniaCompletitud,
  ListadoSorteos,
} from "./_componentes/resultados";

export const metadata: Metadata = { title: msg("rot.res_titulo") };

export default async function Resultados({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const pedida = (Array.isArray(sp.pagina) ? sp.pagina[0] : sp.pagina) ?? "1";
  const api = await apiServidor();
  const [ultimo, listado, sesion] = await Promise.all([
    api.GET("/api/v1/sorteos/ultimo/"),
    // [005] HU-10, T143: la página pedida; fuera de rango se ve como la devuelve la API.
    api.GET("/api/v1/sorteos/", { params: { query: { pagina: pedida } } }),
    obtenerSesion(),
  ]);
  if (!ultimo.data || !listado.data) throw new Error("La API de resultados no respondió");
  const { ultimo: u, pendiente } = ultimo.data;
  const p = listado.data;
  const sorteos = p.elementos;

  if (!u && !pendiente && sorteos.length === 0) {
    return (
      <>
        <h1 className="m-0 mb-6">{msg("rot.res_titulo")}</h1>
        {sesion.es_administrador ? (
          <EmptyState
            icono="list-ordered"
            titulo={msg("vacio.resultados.titulo")}
            explicacion={msg("vacio.resultados.explicacion")}
            accion={{
              texto: msg("vacio.resultados.accion_cargar"),
              href: "/administracion/concursos/nuevo/",
            }}
            accionSecundaria={{
              texto: msg("vacio.resultados.accion_extraccion"),
              href: "/administracion/extracciones/",
            }}
            nota={msg("vacio.resultados_nota_admin")}
          />
        ) : (
          <EmptyState
            icono="list-ordered"
            titulo={msg("vacio.resultados.titulo")}
            explicacion={msg("vacio.resultados.explicacion")}
          />
        )}
      </>
    );
  }

  // [005] HU-07, T124 (ui/patrones.md § 5.1), como templates/resultados/index.html.
  return (
    <>
      <h1 className="m-0 mb-6">{msg("rot.res_titulo")}</h1>
      {u ? (
        <section
          className="flex flex-col gap-4 rounded-card border border-border bg-surface p-4 sm:p-6"
          id="ultimos-resultados"
          aria-labelledby="titulo-ultimos"
        >
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <h2 id="titulo-ultimos" className="m-0">
              {msg("rot.res_ultimos", { numero: u.numero, fecha: fecha(u.fecha) })}
            </h2>
            <Insignia {...insigniaCompletitud(u.completitud)} />
          </div>
          {u.modalidades.map((m) => (
            <div key={m.slug} className="flex flex-col gap-2" data-modalidad-ultimos="">
              <h3 className="m-0 text-lg" translate="no">
                {m.nombre}
              </h3>
              {m.es_premio_extra ? (
                m.conjunto ? (
                  <p className="m-0">
                    {msg("rot.res_numeros_distintos", { n: m.conjunto.length })}
                  </p>
                ) : (
                  <p className="m-0">
                    <Insignia {...insigniaDeClase(m.estado_numeros.texto, "estado--neutral")} />
                  </p>
                )
              ) : m.numeros ? (
                <Bolillas numeros={m.numeros} rotulo={msg("rot.numeros_ganadores")} grande />
              ) : (
                <p className="m-0">
                  <Insignia {...insigniaDeClase(m.estado_numeros.texto, "estado--neutral")} />
                </p>
              )}
              {m.revision_numeros ? (
                <p className="m-0">
                  <Insignia {...insigniaDeClase(msg("rot.en_revision"), "estado--warning")} />
                </p>
              ) : null}
            </div>
          ))}
          <p className="m-0">
            <Link
              data-variante="secundario"
              className={cn(boton({ variante: "secundario" }), "w-full md:w-auto")}
              href={`/resultados/${u.numero}/`}
            >
              <span>{msg("rot.ver_premios")}</span>
            </Link>
          </p>
        </section>
      ) : (
        <p className="m-0 text-muted-foreground">{msg("vacio.resultados.titulo")}</p>
      )}
      {/* [001] AC-1.2, [005] AC-7.6: el próximo sorteo, aparte y después del último publicado. */}
      {pendiente ? (
        <section
          className="mt-6 flex flex-col gap-3 rounded-card border border-border bg-surface p-4 sm:p-6"
          id="concurso-actual"
          aria-labelledby="titulo-actual"
        >
          <h2 id="titulo-actual" className="m-0">
            {msg("rot.res_sorteo_del", { numero: pendiente.numero, fecha: fecha(pendiente.fecha) })}
          </h2>
          <p className="m-0">
            <Insignia {...insigniaDeClase(msg("rot.res_pendientes"), "estado--neutral")} />
          </p>
          <p className="m-0">
            <Link href={`/resultados/${pendiente.numero}/`}>{msg("rot.ver_sorteo")}</Link>
          </p>
        </section>
      ) : null}
      <BusquedaForm />
      {/* [005] HU-10, AC-10.1: la página vuelve al título del listado (ancla + tabIndex -1). */}
      <section className="seccion-detalle" aria-labelledby="todos-los-sorteos" data-seccion="">
        <h2 id="todos-los-sorteos" tabIndex={-1} className="m-0 scroll-mt-4">
          {msg("rot.todos_los_sorteos")}
        </h2>
        {sorteos.length > 0 ? (
          <>
            <BarraResultados
              rango={msgCantidad("res.rango", p.total, {
                desde: p.desde ?? 0,
                hasta: p.hasta ?? 0,
                total: p.total,
              })}
            />
            <ListadoSorteos sorteos={sorteos} />
            <Pagination
              pagina={p.pagina}
              paginas={p.paginas}
              parametros={{ pagina: pedida }}
              ancla="todos-los-sorteos"
            />
          </>
        ) : null}
      </section>
    </>
  );
}
