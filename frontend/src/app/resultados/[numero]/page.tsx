/**
 * Detalle público de un sorteo en Next.js ([001] US1, AC-1.x; [003] FR-041, pantalla 4): el mismo
 * contenido que `templates/resultados/detalle.html`, con `GET /api/v1/sorteos/{numero}/`. Solo lo
 * publicado (Const. VIII). Un sorteo inexistente muestra la página inexistente.
 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { apiServidor } from "@/api/servidor";
import { EmptyState } from "@/components/empty-state";
import { PageHeader } from "@/components/page-header";
import { Insignia } from "@/components/status-badge";
import { boton } from "@/components/ui/variantes";
import { fecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

import { insigniaCompletitud, SeccionModalidad } from "../_componentes/resultados";

type Props = { params: Promise<{ numero: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { numero } = await params;
  return { title: msg("rot.sorteo_numero", { numero }) };
}

export default async function DetalleSorteo({ params }: Props) {
  const { numero } = await params;
  const api = await apiServidor();
  const { data, response } = await api.GET("/api/v1/sorteos/{numero}/", {
    params: { path: { numero: Number(numero) || 0 } },
  });
  if (response.status === 404) notFound();
  if (!data) throw new Error("La API de resultados no respondió");
  return (
    <>
      {/* [005] T107, AC-6.1: PageHeader sin ruta ("← Resultados"), la completitud junto al título,
          la fecha como dato y "Registrar una jugada" como única acción principal. */}
      <PageHeader
        conRuta={false}
        niveles={[
          { texto: msg("nav.resultados"), href: "/resultados/" },
          { texto: msg("rot.sorteo_numero", { numero: data.numero }) },
        ]}
        insignia={<Insignia {...insigniaCompletitud(data.completitud)} />}
        datos={[{ rotulo: msg("rot.fecha_del_sorteo"), valor: fecha(data.fecha) }]}
        acciones={
          data.admite_jugadas ? (
            <Link
              href={`/mis-jugadas/nueva/?concurso=${data.numero}`}
              data-variante="principal"
              className={boton({ variante: "principal", className: "w-full md:w-auto" })}
            >
              <span>{msg("rot.registrar_jugada")}</span>
            </Link>
          ) : undefined
        }
      />
      {data.modalidades.length > 0 ? (
        data.modalidades.map((m) => <SeccionModalidad key={m.slug} m={m} />)
      ) : (
        <EmptyState
          variante="sin_datos"
          icono="circle-dashed"
          nivel={2}
          titulo={msg("rot.sin_modalidades")}
        />
      )}
    </>
  );
}
