/**
 * Registrar una jugada en Next.js ([001] AC-4.1 a AC-4.9; [003] FR-032, FR-041, pantalla 3). Con
 * `?concurso=N` (desde el detalle de un sorteo) el sorteo queda elegido; si no admite jugadas, se
 * avisa como en Django. Si la página se abre con un formulario pendiente ("Volver al formulario",
 * AC-14.4), muestra lo escrito sin enviarlo.
 */
import type { Metadata } from "next";

import { apiServidor } from "@/api/servidor";
import { PageHeader } from "@/components/page-header";
import { Callout } from "@/components/callout";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { msg } from "@/lib/mensajes";
import { formularioReanudado } from "@/lib/reanudar";
import { rutaActual } from "@/lib/sesion";

import { registrarJugada } from "../acciones";
import { sorteosDisponibles, tokenCsrf } from "../_componentes/comunes";
import { FormularioJugada } from "../_componentes/formulario-jugada";

export const metadata: Metadata = { title: msg("rot.registrar_jugada") };

export default async function NuevaJugada({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const sorteos = await sorteosDisponibles();
  const pedido = String((Array.isArray(sp.concurso) ? sp.concurso[0] : sp.concurso) ?? "").trim();
  const elegido = sorteos.find((s) => String(s.numero) === pedido);
  // [001] AC-4.7, AC-4.8: el sorteo pedido no admite jugadas (mismos textos que Django): si existe,
  // ya está cerrado (con números publicados) o su fecha ya pasó; si no, no está disponible.
  let errorSorteo: string | undefined;
  if (pedido && !elegido) {
    const api = await apiServidor();
    const { data } = await api.GET("/api/v1/sorteos/{numero}/", {
      params: { path: { numero: Number(pedido) || 0 } },
    });
    errorSorteo = msg(
      !data
        ? "jugada.concurso_no_disponible"
        : data.modalidades.some((m) => m.numeros)
          ? "jugada.concurso_cerrado"
          : "jugada.concurso_pasado",
    );
  }
  const reanudado = await formularioReanudado();
  const inicial = {
    sorteo: reanudado?.sorteo?.[0] ?? (elegido ? String(elegido.numero) : ""),
    modalidades: reanudado?.modalidades ?? [],
    numeros: reanudado?.numeros ?? [],
  };
  return (
    <>
      <PageHeader
        conRuta={false}
        niveles={[
          { texto: msg("rot.mis_jugadas"), href: "/mis-jugadas/" },
          { texto: msg("rot.registrar_jugada") },
        ]}
      />
      <p>{msg("jugada.intro")}</p>
      {errorSorteo && <Callout variante="danger" rol="alert" texto={errorSorteo} />}
      <FormularioJugada
        accion={registrarJugada}
        sorteos={sorteos}
        inicial={inicial}
        clave={nuevaClaveIdempotencia()}
        csrf={await tokenCsrf()}
        siguiente={await rutaActual()}
        cancelar="/mis-jugadas/"
      />
    </>
  );
}
