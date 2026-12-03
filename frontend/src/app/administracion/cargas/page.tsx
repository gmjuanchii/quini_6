/**
 * "Cargar sorteo" en Next.js ([004] FR-004, FR-006, AC-1.1, AC-1.12, AC-5.4, FR-027): el mismo
 * contenido y orden que `templates/cargas/inicio.html`, con los límites y las cargas anteriores de
 * `GET /api/v1/admin/cargas/`. Componente de servidor: funciona sin scripts (NFR-003); Next.js no
 * decide permisos (presenta el 401/403 de Django).
 */
import type { Metadata } from "next";
import { cookies } from "next/headers";
import Link from "next/link";

import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { BarraResultados } from "@/components/barra-resultados";
import { DataTable, type Fila } from "@/components/data-table";
import { EmptyState } from "@/components/empty-state";
import { Icono, type NombreIcono } from "@/components/icono";
import { PageHeader } from "@/components/page-header";
import { Pagination } from "@/components/pagination";
import { boton, insignia } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fechaHora } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { rutaActual, verificarRespuesta } from "@/lib/sesion";

import { FormularioSubida } from "./_componentes/formulario-subida";

export const metadata: Metadata = { title: msg("carga.titulo") };

type Carga = components["schemas"]["CargaResumen"];

const VARIANTES: Record<string, ["success" | "warning" | "danger" | "neutral", NombreIcono]> = {
  CARGADO: ["success", "circle-check"],
  CARGADO_CON_ADVERTENCIAS: ["warning", "triangle-alert"],
  NO_SE_PUDO_CARGAR: ["danger", "circle-x"],
  PENDIENTE: ["neutral", "info"],
};

function fila(c: Carga): Fila {
  return {
    clave: String(c.id),
    celdas: {
      fecha: (
        <Link
          href={`/administracion/cargas/${c.id}/`}
          className="inline-flex min-h-6 items-center font-semibold text-primary"
        >
          {fechaHora(c.creada_en)}
        </Link>
      ),
      autor: <span className="contenido-usuario">{c.creada_por}</span>,
      resultado: (
        <ul className="m-0 flex list-none flex-col gap-1 p-0">
          {c.archivos.map((a) => {
            const [variante, icono] = VARIANTES[a.resultado] ?? VARIANTES.PENDIENTE!;
            return (
              <li key={a.orden} className="flex flex-wrap items-center gap-2">
                <span className="contenido-usuario">{a.nombre}</span>
                <span className={insignia({ variante })}>
                  <Icono nombre={icono} className="size-4 shrink-0" />
                  <span>{a.resultado_texto}</span>
                </span>
              </li>
            );
          })}
        </ul>
      ),
    },
  };
}

function uno(valor: string | string[] | undefined): string | undefined {
  return Array.isArray(valor) ? valor[0] : valor;
}

export default async function CargarSorteo({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const api = await apiServidor();
  const listado = await api.GET("/api/v1/admin/cargas/", {
    params: { query: { pagina: uno(sp.pagina) ?? "1" } },
  });
  await verificarRespuesta(listado.response);
  if (!listado.data) throw new Error("La API de cargas no respondió");
  const datos = listado.data;
  const csrf = (await cookies()).get("csrftoken")?.value ?? "";

  return (
    <>
      {/* [005] T081: PageHeader (ruta, "← Administrar sorteos" y h1). */}
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
          { texto: msg("carga.titulo") },
        ]}
      />
      <FormularioSubida
        limites={datos.limites}
        clave={nuevaClaveIdempotencia()}
        csrf={csrf}
        siguiente={await rutaActual()}
      />

      <section className="my-6 flex flex-col gap-2" aria-labelledby="cargar-a-mano">
        <h2 id="cargar-a-mano" className="m-0">
          {msg("carga.manual")}
        </h2>
        <p className="m-0 text-muted-foreground">{msg("carga.manual_ayuda")}</p>
        <p className="m-0">
          <Link
            data-variante="secundario"
            href="/administracion/concursos/nuevo/"
            className={boton({ variante: "secundario" })}
          >
            {msg("carga.manual")}
          </Link>
        </p>
      </section>

      <section className="my-6 flex flex-col gap-3" aria-labelledby="cargas-anteriores">
        <h2 id="cargas-anteriores" className="m-0">
          {msg("carga.anteriores")}
        </h2>
        {datos.elementos.length > 0 ? (
          <>
            {/* [005] T099, RN-04: variante sin filtros del listado, la barra solo con el total. */}
            <BarraResultados
              rango={msgCantidad("carga.rango", datos.total, {
                desde: datos.desde ?? 0,
                hasta: datos.hasta ?? 0,
                total: datos.total,
              })}
            />
            <DataTable
              titulo={msg("carga.anteriores")}
              encabezados={[
                // [005] RN-06, T099: tipo de cada columna.
                { id: "fecha", texto: msg("rot.fecha_y_hora"), tipo: "fecha" },
                { id: "autor", texto: msg("rot.ejecutada_por") },
                { id: "resultado", texto: msg("rot.resultado") },
              ]}
              filas={datos.elementos.map(fila)}
              clasesCelda={{ fecha: "whitespace-nowrap align-top", autor: "align-top" }}
              className="overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent max-md:shadow-none"
            />
            <Pagination pagina={datos.pagina} paginas={datos.paginas} parametros={{}} />
          </>
        ) : (
          <EmptyState
            variante="sin_datos"
            icono="upload"
            nivel={3}
            titulo={msg("carga.sin_cargas")}
          />
        )}
      </section>
    </>
  );
}
