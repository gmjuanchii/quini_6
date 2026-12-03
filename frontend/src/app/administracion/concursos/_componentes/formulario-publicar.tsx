"use client";

/**
 * Formulario de la confirmación "Publicar" ([001] AC-2.5 a AC-2.12; [003] FR-033, FR-034; [005]
 * HU-03, T069): envuelve el contenido de `Confirmacion` (dibujado en el servidor) en un `<form>`
 * con las mismas clases que el de la confirmación común y lo envía con `enviarAdmin`; así los
 * errores que devuelve Django ("No se publicó la información", casillas sin marcar) se ven en la
 * misma tarjeta, como en `templates/resultados/admin/publicar.html`. `ErroresPublicar` y
 * `CasillasPublicar` leen el estado del envío del contexto. Sin scripts es un formulario común.
 */
import { createContext, type ReactNode, useActionState, useContext } from "react";

import { Callout } from "@/components/callout";
import { SesionVencida } from "@/components/sesion-vencida";
import { useSinConexion } from "@/components/sin-conexion";
import { msg } from "@/lib/mensajes";

import { CampoDjango } from "./formulario-django";
import { ESTADO_ADMIN_INICIAL, type EstadoAdmin, type Formulario } from "./estado";

type Accion = (anterior: EstadoAdmin, datos: FormData) => Promise<EstadoAdmin>;

const Envio = createContext<{ estado: EstadoAdmin; formulario: Formulario; aviso: ReactNode }>({
  estado: ESTADO_ADMIN_INICIAL,
  formulario: { campos: [], errores: [] } as unknown as Formulario,
  aviso: null,
});

export function FormularioPublicar({
  accion,
  formulario,
  csrf,
  siguiente,
  children,
}: {
  accion: Accion;
  formulario: Formulario;
  csrf: string;
  siguiente: string;
  children: ReactNode;
}) {
  const [estado, enviar] = useActionState(accion, ESTADO_ADMIN_INICIAL);
  const { formulario: refFormulario, cortarSiSinConexion, aviso } = useSinConexion();
  return (
    <>
      {estado.sesionVencida ? (
        <SesionVencida
          pendiente={estado.sesionVencida.pendiente}
          siguiente={siguiente}
          csrf={csrf}
        />
      ) : null}
      <form
        ref={refFormulario}
        action={enviar}
        onSubmit={cortarSiSinConexion}
        className="flex flex-col gap-4"
        noValidate
        data-validar-formulario=""
        data-trabajando=""
      >
        <Envio.Provider value={{ estado, formulario: estado.formulario ?? formulario, aviso }}>
          {children}
        </Envio.Provider>
      </form>
    </>
  );
}

/** Lo que impidió publicar en el último envío (como el bloque `errores` de Django). */
export function ErroresPublicar() {
  const { estado, aviso } = useContext(Envio);
  const errores = [...(estado.formulario?.errores ?? []), ...estado.generales].filter(Boolean);
  return (
    <>
      {aviso}
      {errores.length > 0 ? (
        <Callout variante="danger" rol="alert">
          <p>{msg("rot.adm_no_se_publico")}</p>
          <ul>
            {errores.map((e) => (
              <li key={e}>{e}</li>
            ))}
          </ul>
        </Callout>
      ) : null}
    </>
  );
}

/** Advertencias con su casilla de confirmación y la casilla de cotejo, con lo enviado. */
export function CasillasPublicar({
  advertencias,
  ayudaFinal,
}: {
  advertencias: string[];
  ayudaFinal?: string;
}) {
  const { formulario } = useContext(Envio);
  const porNombre = new Map(formulario.campos.map((c) => [c.nombre, c]));
  const confirmar = porNombre.get("confirmar_advertencias");
  const cotejo = porNombre.get("cotejo");
  return (
    <>
      {advertencias.length > 0 ? (
        <>
          <Callout variante="warning" titulo={msg("rot.adm_advertencias")}>
            <ul className="mb-0">
              {advertencias.map((a) => (
                <li key={a}>{a}</li>
              ))}
            </ul>
          </Callout>
          {confirmar ? <CampoDjango campo={confirmar} /> : null}
        </>
      ) : null}
      {cotejo ? <CampoDjango campo={cotejo} /> : null}
      {ayudaFinal ? <p className="ayuda m-0">{ayudaFinal}</p> : null}
    </>
  );
}
