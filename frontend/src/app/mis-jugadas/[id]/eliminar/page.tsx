/**
 * Eliminar una jugada en Next.js ([001] AC-4.11, RN-08; [003] FR-008, FR-041, pantalla 3; [005]
 * HU-03, T070): la misma Confirmacion que `templates/jugadas/eliminar.html`: "Volver" a la jugada
 * (sin ruta: no es Administración) y la pregunta con el sorteo como `h1`. Página aparte, funciona
 * sin scripts.
 */
import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { Confirmacion } from "@/components/confirmacion";
import { PageHeader } from "@/components/page-header";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { dosDigitos, fecha, pesos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

import { eliminarJugada } from "../../acciones";
import { JugadaNoDisponible, obtenerJugada } from "../../_componentes/comunes";

export const metadata: Metadata = { title: msg("rot.eliminar_jugada") };

export default async function EliminarJugada({ params }: { params: Promise<{ id: string }> }) {
  const j = await obtenerJugada((await params).id);
  if (!j) return <JugadaNoDisponible />;
  if (!j.modificable) redirect(`/mis-jugadas/avisar/?clave=jugada.fija&id=${j.id}`);
  const detalle = `/mis-jugadas/${j.id}/`;
  return (
    <>
      <PageHeader
        conRuta={false}
        conTitulo={false}
        niveles={[
          { texto: msg("rot.jugada_del_sorteo", { numero: j.sorteo.numero }), href: detalle },
          { texto: msg("rot.eliminar_jugada") },
        ]}
      />
      <Confirmacion
        titulo={msg("jugada.eliminar_titulo", { N: j.sorteo.numero })}
        datos={[
          { rotulo: msg("rot.fecha_del_sorteo"), valor: fecha(j.sorteo.fecha) },
          { rotulo: msg("rot.costo"), valor: pesos(j.costo) },
          {
            rotulo: msg("rot.numeros_jugada"),
            valor: j.numeros.map((n) => dosDigitos(n)).join(" "),
          },
        ]}
        consecuencia={{ variante: "danger", texto: msg("jugada.confirmar_eliminacion") }}
        accion={{
          texto: msg("ext.eliminar"),
          variante: "destructivo",
          icono: "trash-2",
          trabajando: msg("form.trabajando_eliminar"),
        }}
        cancelar={detalle}
        accionFormulario={eliminarJugada.bind(null, j.id)}
      >
        <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
      </Confirmacion>
    </>
  );
}
