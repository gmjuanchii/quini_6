/**
 * Mis jugadas en Next.js ([001] US4, US5; [003] AC-8.2, AC-9.3 a AC-9.5, FR-041, pantalla 3): el
 * mismo contenido que `templates/jugadas/lista.html`, con `GET /api/v1/jugadas/` (solo las jugadas
 * propias, Const. IV).
 */
import type { Metadata } from "next";
import Link from "next/link";

import { apiServidor } from "@/api/servidor";
import { BarraResultados } from "@/components/barra-resultados";
import { EmptyState } from "@/components/empty-state";
import { Icono } from "@/components/icono";
import { PageHeader } from "@/components/page-header";
import { Insignia, insigniaDeClase } from "@/components/status-badge";
import { boton, columna } from "@/components/ui/variantes";
import { dosDigitos, fecha, pesos } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

export const metadata: Metadata = { title: msg("rot.mis_jugadas") };

export default async function MisJugadas() {
  const api = await apiServidor();
  const { data, response } = await api.GET("/api/v1/jugadas/");
  await verificarRespuesta(response);
  const jugadas = data ?? [];
  const total = jugadas.length;
  // [005] T108, ui/patrones.md § 3.1 (variante sin filtros), como templates/jugadas/lista.html.
  return (
    <>
      <PageHeader
        conRuta={false}
        niveles={[{ texto: msg("rot.mis_jugadas") }]}
        acciones={
          total > 0 ? (
            <Link
              data-variante="principal"
              className={cn(boton({ variante: "principal" }), "w-full md:w-auto")}
              href="/mis-jugadas/nueva/"
            >
              <Icono nombre="plus" />
              <span>{msg("rot.registrar_jugada")}</span>
            </Link>
          ) : undefined
        }
      />
      {total > 0 ? (
        <>
          <BarraResultados
            rango={msgCantidad("jugada.rango", total, { desde: 1, hasta: total, total })}
          />
          <div className="mt-4 overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent">
            <table className="apilable">
              <caption className="visualmente-oculto">{msg("rot.caption_jugadas")}</caption>
              <thead>
                <tr>
                  <th scope="col" className={columna({ tipo: "numero" })}>
                    {msg("rot.sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "fecha" })}>
                    {msg("rot.fecha_del_sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("rot.numeros")}
                  </th>
                  <th scope="col" className={columna({ tipo: "estado" })}>
                    {msg("rot.aciertos")}
                  </th>
                  <th scope="col" className={columna({ tipo: "cifra" })}>
                    {msg("rot.costo")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {jugadas.map((j) => (
                  <tr key={j.id} id={`jugada-${j.id}`}>
                    <td
                      data-rotulo={msg("rot.sorteo")}
                      className={columna({ tipo: "numero", className: "font-semibold" })}
                    >
                      <Link href={`/mis-jugadas/${j.id}/`}>
                        {msg("rot.numero_sorteo", { numero: j.sorteo.numero })}
                      </Link>
                    </td>
                    <td
                      data-rotulo={msg("rot.fecha_del_sorteo")}
                      className={columna({ tipo: "fecha" })}
                    >
                      {fecha(j.sorteo.fecha)}
                    </td>
                    <td data-rotulo={msg("rot.numeros")} className={columna({ tipo: "texto" })}>
                      <ul className="numeros" aria-label={msg("rot.numeros_jugada")}>
                        {j.numeros.map((n) => (
                          <li key={n} className="bolilla">
                            {dosDigitos(n)}
                          </li>
                        ))}
                      </ul>
                      <p className="m-0 text-xs text-muted-foreground">
                        {msg("rot.participa_en", { modalidades: j.modalidades.join(", ") })}
                      </p>
                    </td>
                    <td data-rotulo={msg("rot.aciertos")} className={columna({ tipo: "estado" })}>
                      <Insignia {...insigniaDeClase(j.estado.texto, j.estado.clase)} />
                    </td>
                    <td data-rotulo={msg("rot.costo")} className={columna({ tipo: "cifra" })}>
                      {pesos(j.costo)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        <EmptyState
          icono="ticket"
          titulo={msg("vacio.jugadas.titulo")}
          explicacion={msg("vacio.jugadas.explicacion")}
          accion={{ texto: msg("vacio.jugadas.accion"), href: "/mis-jugadas/nueva/" }}
        />
      )}
    </>
  );
}
