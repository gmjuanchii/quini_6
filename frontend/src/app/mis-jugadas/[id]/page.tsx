/**
 * Detalle de una jugada en Next.js ([001] US5, AC-5.x, RN-08; [003] FR-041, pantalla 3): el mismo
 * contenido que `templates/jugadas/detalle.html`, con `GET /api/v1/jugadas/{id}/`.
 */
import type { Metadata } from "next";
import Link from "next/link";

import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { ListaDatos } from "@/components/lista-datos";
import { PageHeader } from "@/components/page-header";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { Insignia, insigniaDeClase } from "@/components/status-badge";
import { boton } from "@/components/ui/variantes";
import { dosDigitos, fecha, pesos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

import { ComparacionJugada } from "../_componentes/comparacion";
import { JugadaNoDisponible, obtenerJugada } from "../_componentes/comunes";

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const j = await obtenerJugada((await params).id);
  return {
    title: j
      ? msg("rot.jugada_del_sorteo", { numero: j.sorteo.numero })
      : msg("rot.jugada_no_disponible"),
  };
}

export default async function DetalleJugada({ params }: Props) {
  const j = await obtenerJugada((await params).id);
  if (!j) return <JugadaNoDisponible />;
  const titulo = msg("rot.jugada_del_sorteo", { numero: j.sorteo.numero });
  const accion = "w-full md:w-auto";
  // [005] T108, AC-6.1, AC-6.7 (ui/patrones.md § 3.2), como templates/jugadas/detalle.html.
  return (
    <>
      <PageHeader
        conRuta={false}
        niveles={[{ texto: msg("rot.mis_jugadas"), href: "/mis-jugadas/" }, { texto: titulo }]}
        insignia={<Insignia {...insigniaDeClase(j.resumen.texto, j.resumen.clase)} />}
        acciones={
          j.modificable ? (
            <>
              <Link
                data-variante="secundario"
                className={cn(boton({ variante: "secundario" }), accion)}
                href={`/mis-jugadas/${j.id}/editar/`}
              >
                <span>{msg("rot.editar")}</span>
              </Link>
              <Link
                data-variante="secundario"
                className={cn(boton({ variante: "secundario" }), accion)}
                href={`/mis-jugadas/${j.id}/eliminar/`}
              >
                <Icono nombre="trash-2" />
                <span>{msg("ext.eliminar")}</span>
              </Link>
            </>
          ) : undefined
        }
      />
      <section
        className="flex flex-col gap-4 rounded-card border border-border bg-surface p-4 sm:p-6"
        aria-label={titulo}
      >
        <ListaDatos
          datos={[
            {
              rotulo: msg("rot.sorteo"),
              valor: (
                <a href={`/resultados/${j.sorteo.numero}/`}>
                  {msg("rot.numero_sorteo", { numero: j.sorteo.numero })}
                </a>
              ),
            },
            { rotulo: msg("rot.fecha_del_sorteo"), valor: fecha(j.sorteo.fecha) },
            { rotulo: msg("rot.costo"), valor: pesos(j.costo) },
            { rotulo: msg("rot.participa_en_rotulo"), valor: j.modalidades.join(", ") },
          ]}
        />
        <ul className="numeros" aria-label={msg("rot.numeros_jugada")}>
          {j.numeros.map((n) => (
            <li key={n} className="bolilla">
              {dosDigitos(n)}
            </li>
          ))}
        </ul>
        {j.modificable ? null : <Callout variante="info" texto={msg("jugada.fija")} />}
      </section>
      {j.comparacion.length > 0 ? (
        <SeccionDetalle id="comparacion-titulo" titulo={msg("rot.comparacion_titulo")}>
          <ComparacionJugada numeros={j.numeros} comparacion={j.comparacion} />
        </SeccionDetalle>
      ) : null}
    </>
  );
}
