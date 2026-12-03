/**
 * Búsqueda de sorteos en Next.js ([001] AC-1.x; [003] AC-8.3, FR-012, FR-041, pantalla 4): el mismo
 * comportamiento que `resultados/views_publicas.py :: buscar` con `GET /api/v1/sorteos/buscar/`: un
 * número existente lleva a su detalle; sin número ni fecha, a "Resultados".
 */
import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { apiServidor } from "@/api/servidor";
import { Callout } from "@/components/callout";
import { EmptyState } from "@/components/empty-state";
import { PageHeader } from "@/components/page-header";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { fecha as formatoFecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

import { BusquedaForm, ListadoSorteos } from "../_componentes/resultados";

export const metadata: Metadata = { title: msg("rot.buscar_sorteos") };

type Problema = { detail?: string; errores?: { campo: string; mensaje: string }[] };

function uno(valor: string | string[] | undefined): string {
  return ((Array.isArray(valor) ? valor[0] : valor) ?? "").trim();
}

export default async function Buscar({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const numero = uno(sp.numero);
  const fecha = uno(sp.fecha);
  const api = await apiServidor();
  const { data, error } = await api.GET("/api/v1/sorteos/buscar/", {
    params: { query: { numero, fecha } },
  });
  if (data?.redirigir) redirect(data.redirigir);
  const problema = (error ?? {}) as Problema;
  const errorCampo = problema.errores?.[0];
  // Como Django: el número inválido es un aviso general; la fecha, además, junto al campo.
  const general = errorCampo?.campo === "numero" ? errorCampo.mensaje : problema.detail;
  // [005] AC-7.2, T124: el estado vacío nombra lo buscado (como views_publicas.buscar).
  const sinCoincidencias = data?.mensaje
    ? numero
      ? {
          titulo: msg("busqueda.sin_sorteo", { N: Number(numero) }),
          explicacion: msg("busqueda.sin_sorteo_explicacion"),
        }
      : {
          titulo: msg("busqueda.sin_fecha", { fecha: fechaVisible(fecha) }),
          explicacion: msg("busqueda.sin_fecha_explicacion"),
        }
    : null;
  // [005] HU-07, T124 (ui/patrones.md § 5.1), como templates/resultados/busqueda.html.
  return (
    <>
      <PageHeader
        conRuta={false}
        niveles={[
          { texto: msg("nav.resultados"), href: "/resultados/" },
          { texto: msg("rot.buscar_sorteos") },
        ]}
      />
      {general ? <Callout variante="danger" rol="alert" texto={general} /> : null}
      <BusquedaForm
        numero={numero}
        fechaBuscada={fecha}
        errorFecha={errorCampo?.campo === "fecha" ? errorCampo.mensaje : undefined}
      />
      {sinCoincidencias ? (
        <div className="mt-6">
          <EmptyState
            variante="sin_resultados"
            icono="list-ordered"
            titulo={sinCoincidencias.titulo}
            explicacion={sinCoincidencias.explicacion}
            limpiarHref="/resultados/"
            limpiarTexto={msg("busqueda.ver_todos")}
          />
        </div>
      ) : null}
      {data && data.elementos.length > 0 ? (
        <SeccionDetalle
          id="titulo-resultados-busqueda"
          titulo={msg("rot.sorteos_del", { fecha: fechaVisible(fecha) })}
        >
          <ListadoSorteos sorteos={data.elementos} />
        </SeccionDetalle>
      ) : null}
    </>
  );
}

/** "AAAA-MM-DD" (el calendario sin scripts) o "dd/mm/aaaa", como dd/mm/aaaa. */
function fechaVisible(valor: string): string {
  return /^\d{4}-\d{2}-\d{2}$/.test(valor) ? formatoFecha(valor) : valor;
}
