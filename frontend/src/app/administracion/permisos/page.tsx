/**
 * "Administrar permisos" en Next.js ([004] HU-04, AC-4.1, AC-4.2, AC-4.7, FR-027): el mismo
 * contenido que `templates/cuentas/permisos.html`, con `GET /api/v1/admin/permisos/`. Componente
 * de servidor: funciona sin scripts; Next.js no decide permisos.
 */
import type { Metadata } from "next";
import { cookies } from "next/headers";

import { apiServidor } from "@/api/servidor";
import { ActionMenu } from "@/components/action-menu";
import { BarraResultados } from "@/components/barra-resultados";
import { DataTable } from "@/components/data-table";
import { EmptyState } from "@/components/empty-state";
import { Pagination } from "@/components/pagination";
import { PageHeader } from "@/components/page-header";
import { insignia } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fechaHora } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { rutaActual, verificarRespuesta } from "@/lib/sesion";

import { FormularioOtorgar } from "./_componentes/formulario-otorgar";

export const metadata: Metadata = { title: msg("permisos.titulo") };

const INICIO = "/administracion/permisos/";

function uno(valor: string | string[] | undefined): string | undefined {
  return Array.isArray(valor) ? valor[0] : valor;
}

export default async function AdministrarPermisos({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const api = await apiServidor();
  const respuesta = await api.GET("/api/v1/admin/permisos/", {
    params: { query: { pagina: uno(sp.pagina) ?? "1" } },
  });
  await verificarRespuesta(respuesta.response, { continuarEnAccion: true });
  const datos = respuesta.data;
  const csrf = (await cookies()).get("csrftoken")?.value ?? "";
  return (
    <>
      {/* [005] T135, UX-NAV-04: PageHeader con "← Administración". */}
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("permisos.titulo") },
        ]}
      />

      <section className="my-4 flex flex-col gap-3" aria-labelledby="administradores">
        <h2 id="administradores" className="m-0">
          {msg("permisos.administradores")}
        </h2>
        <DataTable
          titulo={msg("permisos.administradores")}
          encabezados={[{ id: "cuenta", texto: msg("permisos.col_cuenta") }]}
          filas={(datos?.administradores ?? []).map((a) => ({
            clave: String(a.id),
            datos: { "data-administrador": a.correo },
            celdas: {
              cuenta: (
                <span className="contenido-usuario">
                  {a.correo}
                  {a.es_cuenta_actual && (
                    <span className={insignia({ variante: "info", className: "ml-2" })}>
                      {msg("permisos.cuenta_actual")}
                    </span>
                  )}
                </span>
              ),
              acciones: (
                <ActionMenu
                  nombre={`${msg("rot.acciones")}: ${a.correo}`}
                  opciones={[
                    {
                      texto: msg("permisos.quitar"),
                      href: `${INICIO}${a.id}/quitar/`,
                      icono: "x",
                      destructivo: true,
                      confirmar: true,
                    },
                  ]}
                />
              ),
            },
          }))}
          clasesCelda={{ acciones: "whitespace-nowrap md:text-right" }}
          columnaAcciones={msg("rot.acciones")}
          className="overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent max-md:shadow-none"
        />
      </section>

      <section className="my-6 flex flex-col gap-3" aria-labelledby="otorgar">
        <h2 id="otorgar" className="m-0">
          {msg("permisos.otorgar")}
        </h2>
        <FormularioOtorgar
          clave={nuevaClaveIdempotencia()}
          csrf={csrf}
          siguiente={await rutaActual()}
        />
      </section>

      <section className="my-6 flex flex-col gap-3" aria-labelledby="historial-permisos">
        <h2 id="historial-permisos" className="m-0">
          {msg("permisos.historial")}
        </h2>
        {datos && datos.historial.elementos.length > 0 ? (
          <>
            {/* [005] T099, RN-04: variante sin filtros del listado, la barra solo con el total. */}
            <BarraResultados
              rango={msgCantidad("permisos.rango", datos.historial.total, {
                desde: datos.historial.desde ?? 0,
                hasta: datos.historial.hasta ?? 0,
                total: datos.historial.total,
              })}
            />
            <DataTable
              titulo={msg("permisos.historial")}
              encabezados={[
                // [005] RN-06, T099: tipo de cada columna.
                { id: "fecha", texto: msg("permisos.col_fecha_hora"), tipo: "fecha" },
                { id: "autor", texto: msg("permisos.col_autor") },
                { id: "cuenta", texto: msg("permisos.col_cuenta") },
                { id: "accion", texto: msg("permisos.col_accion"), tipo: "estado" },
              ]}
              filas={datos.historial.elementos.map((c, i) => ({
                clave: `${c.fecha_hora}-${i}`,
                celdas: {
                  fecha: fechaHora(c.fecha_hora),
                  autor: <span className="contenido-usuario">{c.autor}</span>,
                  cuenta: <span className="contenido-usuario">{c.cuenta}</span>,
                  accion: c.accion_texto,
                },
              }))}
              clasesCelda={{ fecha: "whitespace-nowrap" }}
              className="overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent max-md:shadow-none"
            />
            <Pagination
              pagina={datos.historial.pagina}
              paginas={datos.historial.paginas}
              parametros={{}}
            />
          </>
        ) : (
          <EmptyState
            variante="sin_datos"
            icono="users"
            nivel={3}
            titulo={msg("permisos.sin_historial")}
          />
        )}
      </section>
    </>
  );
}
