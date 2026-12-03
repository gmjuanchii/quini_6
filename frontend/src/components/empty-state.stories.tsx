// [003] contracts/componentes.md: EmptyState con todos sus estados (Storybook, pedido § 7.3).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { EmptyState } from "./empty-state";

const meta = {
  title: "Componentes/EmptyState",
  component: EmptyState,
  args: {
    titulo: msg("vacio.extracciones.titulo"),
    explicacion: msg("vacio.extracciones.explicacion"),
    icono: "download",
  },
} satisfies Meta<typeof EmptyState>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const SinDatos: Historia = {};
export const SinDatosConAccion: Historia = {
  args: {
    titulo: msg("vacio.jugadas.titulo"),
    explicacion: msg("vacio.jugadas.explicacion"),
    icono: "ticket",
    accion: { texto: msg("vacio.jugadas.accion"), href: "#" },
  },
};
export const SinResultados: Historia = {
  args: {
    variante: "sin_resultados",
    titulo: msg("vacio.filtro.titulo"),
    explicacion: msg("vacio.filtro.explicacion", { filtro: msg("etiqueta.con_error") }),
    limpiarHref: "#",
    icono: undefined,
  },
};

// [005] T056, ui/patrones.md § 3.4: un estado vacío por icono acorde al contenido; nivel 3 dentro de
// una sección con su h2.
const ICONOS_VACIO = [
  "ticket",
  "list-ordered",
  "chart-column",
  "circle-dashed",
  "upload",
  "users",
  "filter-x",
] as const;
export const IconosDelPatron: Historia = {
  render: () => (
    <div className="flex flex-col gap-4">
      {ICONOS_VACIO.map((icono) => (
        <EmptyState
          key={icono}
          icono={icono}
          variante={icono === "filter-x" ? "sin_resultados" : "sin_datos"}
          titulo={icono}
          nivel={3}
        />
      ))}
    </div>
  ),
  args: { titulo: "" },
};
