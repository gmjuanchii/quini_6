// [005] AC-4.7, T051: AvisoCambios envolviendo un formulario (escribir y seguir el enlace pide confirmar).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { AvisoCambios } from "./aviso-cambios";
import { accionesFormulario, boton } from "./ui/variantes";

const meta = {
  title: "Componentes/AvisoCambios",
  component: AvisoCambios,
  args: {
    mensaje: msg("form.salir_sin_guardar"),
    children: (
      <form className="flex flex-col gap-4" onSubmit={(e) => e.preventDefault()}>
        <div className="campo">
          <label htmlFor="costo">{msg("rot.costo")}</label>
          <input id="costo" name="costo" inputMode="decimal" />
        </div>
        <div className={accionesFormulario()}>
          <a
            href="#cancelar"
            data-cancelar=""
            data-variante="secundario"
            className={boton({ variante: "secundario" })}
          >
            {msg("rot.cancelar")}
          </a>
          <button
            type="submit"
            data-variante="principal"
            className={boton({ variante: "principal" })}
          >
            {msg("rot.guardar_cambios")}
          </button>
        </div>
      </form>
    ),
  },
} satisfies Meta<typeof AvisoCambios>;
export default meta;
export const ConFormulario: StoryObj<typeof meta> = {};
