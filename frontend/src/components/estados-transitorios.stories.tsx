// [005] T059, UX-SIS-02: Toast, Skeleton y BotonEnviar en la galería (faltaban).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { BotonEnviar } from "./boton-enviar";
import { mostrarAviso, Toaster } from "./toaster";
import { Skeleton } from "./ui/skeleton";

const meta = {
  title: "Componentes/Estados transitorios",
  component: Toaster,
  args: { etiquetaRegion: msg("aviso.region") },
} satisfies Meta<typeof Toaster>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Toast: Historia = {
  render: (args) => (
    <>
      <button
        type="button"
        onClick={() =>
          mostrarAviso(
            { tipo: "exito", texto: msg("eliminar.hecho", { numero: 3319 }) },
            msg("aviso.cerrar"),
          )
        }
      >
        Mostrar aviso
      </button>
      <Toaster {...args} />
    </>
  ),
};
export const Esqueleto: Historia = {
  render: () => <Skeleton className="h-6 w-64" />,
};
export const BotonEnviarEnReposo: Historia = {
  render: () => (
    <form onSubmit={(e) => e.preventDefault()}>
      <BotonEnviar textoTrabajando={msg("form.trabajando_guardar")}>
        {msg("rot.guardar_cambios")}
      </BotonEnviar>
    </form>
  ),
};
export const BotonEnviarTrabajando: Historia = {
  render: () => (
    <form onSubmit={(e) => e.preventDefault()}>
      <BotonEnviar trabajando textoTrabajando={msg("form.trabajando_guardar")}>
        {msg("rot.guardar_cambios")}
      </BotonEnviar>
    </form>
  ),
};
