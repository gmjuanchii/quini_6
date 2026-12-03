/**
 * Filtros ([005] RN-03, R-06, AC-5.2, AC-5.7, AC-5.9; contracts/componentes.md § 2): generaliza
 * `FiltrosSorteos` con el mismo marcado que `templates/ui/_filtros.html`. Formulario GET dentro de
 * `<details>` "Filtros (n)" (plegado en el teléfono, abierto si hay un error; desplegado desde 768 px
 * con `::details-content`); grupos en `fieldset` con leyenda; "Aplicar filtros" secundario al pie,
 * nunca envío automático. Componente de servidor (los campos de fecha son `DateField`).
 */
import { DateField } from "@/components/date-field";
import { Icono } from "@/components/icono";
import { boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

export type CampoFiltroGenerico = {
  nombre: string;
  etiqueta: string;
  valor?: string;
  error?: string;
  tipo: "select" | "numero" | "fecha";
  opciones?: { valor: string; texto: string }[];
  /** Texto de la opción vacía de un `select` ("Todos" por omisión). */
  todos?: string;
};

export type GrupoFiltros = { leyenda: string; campos: CampoFiltroGenerico[] };

export type DatosFiltrosGenericos = {
  accion: string;
  /** Nombre del formulario de búsqueda ("Filtrar sorteos" por omisión). */
  nombre?: string;
  aplicados: number;
  abierto: boolean;
  grupos: GrupoFiltros[];
  /** Parámetros que el formulario conserva sin mostrarlos (p. ej. el orden de la tabla). */
  ocultos?: Record<string, string>;
};

const CONTROL =
  "min-h-control min-w-0 rounded-control border border-border-input bg-surface px-3 text-foreground";

function Campo({ c }: { c: CampoFiltroGenerico }) {
  const id = `filtro-${c.nombre}`;
  if (c.tipo === "fecha") {
    return (
      <DateField
        campo={{ id, nombre: c.nombre, etiqueta: c.etiqueta, valor: c.valor ?? "", error: c.error }}
      />
    );
  }
  const error = c.error ? `${id}_error` : undefined;
  return (
    <div
      className={cn("campo flex min-w-0 flex-col gap-1.5", c.error && "campo--error")}
      data-campo={c.nombre}
    >
      <label htmlFor={id} className="font-medium">
        {c.etiqueta}
      </label>
      {c.tipo === "select" ? (
        <select
          id={id}
          name={c.nombre}
          defaultValue={c.valor ?? ""}
          className={CONTROL}
          aria-invalid={c.error ? true : undefined}
          aria-describedby={error}
        >
          <option value="">{c.todos ?? msg("listado.todos")}</option>
          {(c.opciones ?? []).map((o) => (
            <option key={o.valor} value={o.valor}>
              {o.texto}
            </option>
          ))}
        </select>
      ) : (
        <input
          type="text"
          inputMode="numeric"
          autoComplete="off"
          id={id}
          name={c.nombre}
          defaultValue={c.valor ?? ""}
          className={CONTROL}
          aria-invalid={c.error ? true : undefined}
          aria-describedby={error}
        />
      )}
      {c.error ? (
        <p
          className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
          id={error}
        >
          <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
          <span>{c.error}</span>
        </p>
      ) : null}
    </div>
  );
}

export function Filtros({ datos }: { datos: DatosFiltrosGenericos }) {
  return (
    <details className="filtros" data-filtros="" open={datos.abierto || undefined}>
      <summary data-variante="secundario" className={boton({ variante: "secundario" })}>
        {msg("listado.filtros_n", { n: datos.aplicados })}
      </summary>
      <form
        method="get"
        action={datos.accion}
        role="search"
        aria-label={datos.nombre ?? msg("listado.filtrar_aria")}
        noValidate
        data-validar-formulario=""
        data-trabajando=""
        className="filtros__formulario"
      >
        {Object.entries(datos.ocultos ?? {}).map(([nombre, valor]) => (
          <input key={nombre} type="hidden" name={nombre} value={valor} />
        ))}
        <div className="filtros__grupos">
          {datos.grupos.map((g) => (
            <fieldset key={g.leyenda} className="filtros__grupo">
              <legend>{g.leyenda}</legend>
              <div className="filtros__campos">
                {g.campos.map((c) => (
                  <Campo key={c.nombre} c={c} />
                ))}
              </div>
            </fieldset>
          ))}
        </div>
        <div className="flex flex-col md:flex-row md:justify-end">
          <button
            type="submit"
            data-variante="secundario"
            className={boton({ variante: "secundario", className: "w-full md:w-auto" })}
            data-texto-trabajando={msg("form.trabajando_consultar")}
          >
            <span data-texto-boton="">{msg("listado.aplicar")}</span>
          </button>
        </div>
      </form>
    </details>
  );
}
