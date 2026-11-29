/**
 * FiltrosSorteos ([004] FR-031, FR-032, AC-6.2 a AC-6.9, AC-6.11, contracts/componentes.md § 4.1):
 * mismo marcado que `templates/ui/_filtros_sorteos.html`. Formulario GET dentro de `<details>`
 * (abierto si hay filtros aplicados o errores): funciona sin scripts y los filtros quedan en la
 * dirección. Los errores los decide Django (422 por campo) y se muestran junto a cada campo.
 */
import Link from "next/link";

import { DateField } from "@/components/date-field";
import { Icono } from "@/components/icono";
import { boton } from "@/components/ui/variantes";
import { msg, type ClaveMensaje } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

export type OpcionFiltro = { valor: string; texto: string };

export type DatosFiltros = {
  accion: string;
  /** Valores a mostrar: los aplicados o, con errores, lo que la persona escribió. */
  valores: Partial<Record<CampoFiltro, string>>;
  /** Campo → texto del error (del catálogo, como lo devuelve Django). */
  errores: Partial<Record<CampoFiltro, string>>;
  aplicados: number;
  resumen: string;
  anios: number[];
  estados: OpcionFiltro[];
  revisiones: OpcionFiltro[];
};

export type CampoFiltro =
  "anio" | "numero_desde" | "numero_hasta" | "fecha_desde" | "fecha_hasta" | "estado" | "revision";

const CAMPO = "campo flex min-w-0 flex-col gap-1.5";
const CONTROL =
  "min-h-control min-w-0 rounded-control border border-border-input bg-surface px-3 text-foreground";

function ErrorCampo({ nombre, texto }: { nombre: string; texto?: string }) {
  if (!texto) return null;
  return (
    <p
      className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
      id={`filtro-${nombre}_error`}
    >
      <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
      <span>{texto}</span>
    </p>
  );
}

function Desplegable({
  nombre,
  clave,
  opciones,
  datos,
}: {
  nombre: CampoFiltro;
  clave: ClaveMensaje;
  opciones: OpcionFiltro[];
  datos: DatosFiltros;
}) {
  const error = datos.errores[nombre];
  return (
    <div className={cn(CAMPO, error && "campo--error")} data-campo={nombre}>
      <label htmlFor={`filtro-${nombre}`} className="font-medium">
        {msg(clave)}
      </label>
      <select
        id={`filtro-${nombre}`}
        name={nombre}
        defaultValue={datos.valores[nombre] ?? ""}
        className={CONTROL}
        aria-invalid={error ? "true" : undefined}
        aria-describedby={error ? `filtro-${nombre}_error` : undefined}
      >
        <option value="">{msg("listado.todos")}</option>
        {opciones.map((o) => (
          <option key={o.valor} value={o.valor}>
            {o.texto}
          </option>
        ))}
      </select>
      <ErrorCampo nombre={nombre} texto={error} />
    </div>
  );
}

function Numero({
  nombre,
  clave,
  datos,
}: {
  nombre: CampoFiltro;
  clave: ClaveMensaje;
  datos: DatosFiltros;
}) {
  const error = datos.errores[nombre];
  return (
    <div className={cn(CAMPO, error && "campo--error")} data-campo={nombre}>
      <label htmlFor={`filtro-${nombre}`} className="font-medium">
        {msg(clave)}
      </label>
      <input
        type="text"
        inputMode="numeric"
        autoComplete="off"
        id={`filtro-${nombre}`}
        name={nombre}
        defaultValue={datos.valores[nombre] ?? ""}
        className={CONTROL}
        aria-invalid={error ? "true" : undefined}
        aria-describedby={error ? `filtro-${nombre}_error` : undefined}
      />
      <ErrorCampo nombre={nombre} texto={error} />
    </div>
  );
}

export function FiltrosSorteos({ datos }: { datos: DatosFiltros }) {
  const abierto = datos.aplicados > 0 || Object.keys(datos.errores).length > 0;
  return (
    <>
      <details
        className="filtros rounded-card border border-border bg-surface p-4 shadow-1"
        data-filtros-sorteos=""
        open={abierto}
      >
        <summary className="cursor-pointer font-semibold">
          {msg("listado.filtros")}
          {datos.aplicados > 0 && (
            <>
              {" "}
              <span className="font-normal text-muted-foreground">
                {msg("listado.filtros_aplicados", { n: datos.aplicados })}
              </span>
            </>
          )}
        </summary>
        <form
          method="get"
          action={datos.accion}
          role="search"
          aria-label={msg("listado.filtrar_aria")}
          noValidate
          className="mt-4 flex flex-col gap-4"
        >
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Desplegable
              nombre="anio"
              clave="listado.anio"
              opciones={datos.anios.map((a) => ({ valor: String(a), texto: String(a) }))}
              datos={datos}
            />
            <Numero nombre="numero_desde" clave="listado.numero_desde" datos={datos} />
            <Numero nombre="numero_hasta" clave="listado.numero_hasta" datos={datos} />
            {(["fecha_desde", "fecha_hasta"] as const).map((nombre) => (
              <DateField
                key={nombre}
                campo={{
                  id: `filtro-${nombre}`,
                  nombre,
                  etiqueta: msg(
                    nombre === "fecha_desde" ? "listado.fecha_desde" : "listado.fecha_hasta",
                  ),
                  valor: datos.valores[nombre] ?? "",
                  error: datos.errores[nombre],
                }}
              />
            ))}
            <Desplegable
              nombre="estado"
              clave="listado.estado"
              opciones={datos.estados}
              datos={datos}
            />
            <Desplegable
              nombre="revision"
              clave="listado.revision"
              opciones={datos.revisiones}
              datos={datos}
            />
          </div>
          <div className="flex flex-wrap gap-3">
            <button type="submit" className={boton({ variante: "principal" })}>
              <span data-texto-boton="">{msg("listado.aplicar")}</span>
            </button>
            <Link href={datos.accion} className={boton({ variante: "secundario" })}>
              <Icono nombre="filter-x" />
              <span>{msg("listado.quitar")}</span>
            </Link>
          </div>
        </form>
      </details>
      {datos.resumen && (
        <p className="m-0 text-sm text-muted-foreground" data-resumen-filtros="">
          {datos.resumen}
        </p>
      )}
    </>
  );
}
