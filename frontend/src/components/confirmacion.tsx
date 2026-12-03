/**
 * Confirmacion ([005] RN-09, R-11, contracts/componentes.md § 1; ui/patrones.md § 3.5): componente
 * de servidor con el mismo marcado que `templates/ui/_confirmacion.html`. Tarjeta centrada de 32 rem:
 * título en forma de pregunta, datos, aviso de consecuencias, el contenido propio (`children`: campo
 * de confirmación y campos ocultos) y el pie con "Cancelar" (secundario, primero en el DOM, con el
 * foco inicial) y la acción. `ConfirmDialog` recibe esta confirmación ya dibujada como `children`.
 */
import Link from "next/link";
import type { ReactNode } from "react";

import { BotonEnviar } from "@/components/boton-enviar";
import { Callout, type VarianteCallout } from "@/components/callout";
import type { NombreIcono } from "@/components/icono";
import { ListaDatos, type Dato } from "@/components/lista-datos";
import { accionesFormulario, boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export type AccionConfirmacion = {
  texto: string;
  variante: "principal" | "destructivo";
  icono?: NombreIcono;
  trabajando?: string;
};

export function Confirmacion({
  titulo,
  datos,
  consecuencia,
  accion,
  cancelar,
  accionFormulario,
  formulario,
  children,
}: {
  titulo: string;
  datos?: Dato[];
  /** Aviso de consecuencias; `detalle` (una segunda oración) y `lista` (lo que se pierde),
   * opcionales, dentro del mismo aviso. */
  consecuencia?: { variante: VarianteCallout; texto: string; detalle?: string; lista?: string[] };
  accion: AccionConfirmacion;
  cancelar: string;
  /** Destino del formulario común (sin `formulario`). */
  accionFormulario?: string | ((datos: FormData) => void | Promise<void>);
  /** Reemplaza el `<form>` cuando el envío devuelve un estado (errores de Django que se muestran
   * en la misma confirmación): un componente de cliente que dibuja su propio `<form>` con las
   * mismas clases y atributos alrededor del contenido. */
  formulario?: (contenido: ReactNode) => ReactNode;
  children?: ReactNode;
}) {
  const contenido = (
    <>
      <h1 className="m-0 text-2xl" id="confirmacion-titulo">
        {titulo}
      </h1>
      {datos && datos.length > 0 ? <ListaDatos datos={datos} /> : null}
      {consecuencia ? (
        <Callout variante={consecuencia.variante} texto={consecuencia.texto}>
          {consecuencia.detalle ? <p>{consecuencia.detalle}</p> : null}
          {consecuencia.lista && consecuencia.lista.length > 0 ? (
            <ul className="mb-0 pl-5" data-lista-aviso="">
              {consecuencia.lista.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          ) : null}
        </Callout>
      ) : null}
      {children}
      <div className={accionesFormulario()}>
        {/* [003] AC-2.3: la salida segura recibe el foco inicial ([005] ui/patrones.md § 8). */}
        <Link
          href={cancelar}
          data-variante="secundario"
          data-cancelar=""
          className={boton({ variante: "secundario" })}
          autoFocus
        >
          {msg("rot.cancelar")}
        </Link>
        {/* BotonEnviar: estado "…ando…" mientras responde la Server Action ([003] FR-034). */}
        <BotonEnviar
          variante={accion.variante}
          icono={accion.icono}
          textoTrabajando={accion.trabajando ?? accion.texto}
        >
          {accion.texto}
        </BotonEnviar>
      </div>
    </>
  );
  return (
    <div
      className="confirmacion mx-auto w-full max-w-confirmacion rounded-card border border-border bg-surface p-4 sm:p-6"
      data-confirmacion=""
    >
      {formulario ? (
        formulario(contenido)
      ) : (
        <form
          method="post"
          action={accionFormulario}
          className="flex flex-col gap-4"
          noValidate
          data-validar-formulario=""
          data-trabajando=""
        >
          {contenido}
        </form>
      )}
    </div>
  );
}
