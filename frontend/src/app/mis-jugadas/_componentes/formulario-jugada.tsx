"use client";

/**
 * Formulario de jugada ([001] AC-4.1 a AC-4.10, RN-06; [003] FR-031 a FR-034, FR-041): el mismo
 * contenido que `templates/jugadas/formulario.html`, enviado con una Server Action
 * (`useActionState`). Sin scripts es un formulario común que la Server Action procesa igual. Si la
 * jugada repite otra del mismo sorteo, Django responde 409 y se ofrece "Guardar igual".
 */
import Link from "next/link";
import { Fragment, useActionState, useState } from "react";

import type { components } from "@/api/esquema";
import { AccionesFormulario } from "@/components/acciones-formulario";
import { AvisoCambios } from "@/components/aviso-cambios";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { Field } from "@/components/field";
import { SelectorNumeros } from "@/components/selector-numeros";
import { SesionVencida } from "@/components/sesion-vencida";
import { useSinConexion } from "@/components/sin-conexion";
import { boton } from "@/components/ui/variantes";
import { ESTADO_INICIAL, type EstadoFormulario } from "@/lib/acciones-estado";
import { fecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

import { modalidadesDe, SelectorModalidades } from "./selector-modalidades";

type SorteoDisponible = components["schemas"]["SorteoDisponible"];

export function FormularioJugada({
  accion,
  sorteos,
  inicial,
  clave,
  csrf,
  siguiente,
  cancelar,
  edicion = false,
}: {
  accion: (anterior: EstadoFormulario, datos: FormData) => Promise<EstadoFormulario>;
  sorteos: SorteoDisponible[];
  inicial: { sorteo: string; modalidades: string[]; numeros: string[] };
  clave: string;
  csrf: string;
  siguiente: string;
  cancelar: string;
  edicion?: boolean;
}) {
  const [estado, enviar, enviando] = useActionState(accion, ESTADO_INICIAL);
  const { formulario, cortarSiSinConexion, aviso } = useSinConexion();
  const valores = estado.valores
    ? {
        sorteo: estado.valores.sorteo ?? "",
        modalidades: (estado.valores.modalidades ?? "").split(",").filter(Boolean),
        numeros: (estado.valores.numeros ?? "").split(",").filter(Boolean),
      }
    : inicial;
  const [sorteo, setSorteo] = useState(valores.sorteo);
  const duplicado = estado.general === msg("jugada.duplicada");
  const textoEnviar = edicion ? msg("rot.guardar_cambios") : msg("rot.registrar_jugada_boton");
  const trabajando = edicion ? msg("form.trabajando_guardar") : msg("form.trabajando_registrar");

  return (
    <>
      {estado.sesionVencida && (
        <SesionVencida
          pendiente={estado.sesionVencida.pendiente}
          siguiente={siguiente}
          csrf={csrf}
        />
      )}
      {/* [005] AC-4.7, T079: aviso de cambios sin guardar. */}
      <AvisoCambios mensaje={msg("form.salir_sin_guardar")}>
        <form
          ref={formulario}
          action={enviar}
          onSubmit={cortarSiSinConexion}
          noValidate
          id="form-jugada"
          className="my-4 grid max-w-xl gap-4 rounded-card border border-border bg-surface p-4 sm:p-6"
        >
          <input type="hidden" name="clave_idempotencia" value={clave} />
          {aviso}
          {duplicado ? (
            <Callout
              variante="warning"
              rol="alert"
              texto={msg("jugada.duplicada")}
              className="flex-wrap"
            >
              <div className="my-3 flex flex-wrap items-center gap-2">
                <BotonEnviar
                  name="confirmar_duplicado"
                  value="1"
                  textoTrabajando={msg("form.trabajando_guardar")}
                >
                  {msg("rot.guardar_igual")}
                </BotonEnviar>
                <Link
                  data-variante="secundario"
                  className={boton({ variante: "secundario" })}
                  href="/mis-jugadas/"
                >
                  {msg("rot.cancelar")}
                </Link>
              </div>
            </Callout>
          ) : (
            estado.general &&
            !estado.errores.sorteo &&
            Object.keys(estado.errores).length === 0 && (
              <Callout variante="danger" rol="alert" texto={estado.general} />
            )
          )}

          {/* React reinicia el formulario al terminar la acción: con otros valores enviados, los campos
              se montan de nuevo con ellos (AC-4.19: lo elegido se conserva). */}
          <Fragment key={JSON.stringify(valores)}>
            <Field
              id="id_sorteo"
              etiqueta={msg("jugada.campo_sorteo")}
              error={estado.errores.sorteo}
              className="campo"
            >
              <select
                name="sorteo"
                defaultValue={valores.sorteo}
                onChange={(e) => setSorteo(e.currentTarget.value)}
              >
                <option value="">{msg("jugada.opcion_sorteo")}</option>
                {sorteos.map((s) => (
                  <option key={s.numero} value={s.numero}>
                    {msg("rot.opcion_sorteo", { numero: s.numero, fecha: fecha(s.fecha) })}
                  </option>
                ))}
              </select>
            </Field>

            <SelectorModalidades
              opciones={modalidadesDe(sorteos, sorteo)}
              iniciales={valores.modalidades}
              error={estado.errores.modalidades}
            />

            <SelectorNumeros
              iniciales={valores.numeros}
              errores={estado.errores.numeros ? [estado.errores.numeros] : []}
            />
          </Fragment>

          {/* [005] RN-01, RN-02, T079: pie común ("Cancelar" secundario a la izquierda). */}
          <AccionesFormulario cancelar={cancelar}>
            <BotonEnviar
              variante={duplicado ? "secundario" : "principal"}
              trabajando={enviando}
              textoTrabajando={trabajando}
            >
              {textoEnviar}
            </BotonEnviar>
          </AccionesFormulario>
        </form>
      </AvisoCambios>
    </>
  );
}
