/**
 * Variantes de los componentes a partir de `ui/variantes.json` ([003] R-04): las mismas clases que
 * el filtro `{% clases %}` de Django. Nunca se escriben aquí clases de variante a mano.
 */
import { cva, type VariantProps } from "class-variance-authority";

import definiciones from "../../../../ui/variantes.json";

type Definicion = {
  base: string;
  variantes: Record<string, string>;
  tamanos: Record<string, string>;
};

function definicion<K extends Exclude<keyof typeof definiciones, "$comentario">>(componente: K) {
  return definiciones[componente] as unknown as Definicion;
}

const d = {
  boton: definicion("boton"),
  insignia: definicion("insignia"),
  aviso: definicion("aviso"),
  toast: definicion("toast"),
  vacio: definicion("vacio"),
  columna: definicion("columna"),
  acciones_formulario: definicion("acciones_formulario"),
};

export const boton = cva(d.boton.base, {
  variants: {
    variante: d.boton.variantes as Record<
      "principal" | "secundario" | "destructivo" | "fantasma" | "enlace",
      string
    >,
    tamano: d.boton.tamanos as Record<"md" | "sm", string>,
  },
  defaultVariants: { variante: "principal", tamano: "md" },
});

/** [004] AC-7.1: las variantes de `InsigniaRevision` también salen de `ui/variantes.json`. */
export type VarianteInsignia =
  | "info"
  | "success"
  | "warning"
  | "danger"
  | "neutral"
  | "revision-error"
  | "revision-individual"
  | "revision-advertencia"
  | "revision-listo"
  | "revision-sin-pendientes";

export const insignia = cva(d.insignia.base, {
  variants: {
    variante: d.insignia.variantes as Record<VarianteInsignia, string>,
  },
  defaultVariants: { variante: "neutral" },
});

export const aviso = cva(d.aviso.base, {
  variants: {
    variante: d.aviso.variantes as Record<"info" | "success" | "warning" | "danger", string>,
  },
  defaultVariants: { variante: "info" },
});

export const toast = cva(d.toast.base, {
  variants: {
    variante: d.toast.variantes as Record<"success" | "info" | "warning" | "error", string>,
  },
  defaultVariants: { variante: "info" },
});

export const vacio = cva(d.vacio.base, {
  variants: {
    variante: d.vacio.variantes as Record<"sin_datos" | "sin_resultados", string>,
  },
  defaultVariants: { variante: "sin_datos" },
});

/** [005] RN-06, T057: tipo de columna de DataTable (ui/patrones.md § 4.4). */
export type TipoColumna = "texto" | "numero" | "fecha" | "cifra" | "estado" | "acciones";
export const columna = cva(d.columna.base, {
  variants: { tipo: d.columna.variantes as Record<TipoColumna, string> },
  defaultVariants: { tipo: "texto" },
});

/** [005] RN-01, RN-02, T075: pie de formulario y de confirmación (ui/patrones.md § 3.3). */
export const accionesFormulario = cva(d.acciones_formulario.base);

export type VariantesBoton = VariantProps<typeof boton>;
export type VariantesAviso = VariantProps<typeof aviso>;
