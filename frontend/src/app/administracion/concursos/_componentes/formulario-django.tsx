"use client";

/**
 * Formulario de Administración de sorteos ([001] US2, US7; [003] FR-033, FR-034, FR-041): dibuja un
 * formulario de Django descrito campo por campo por la API (mismos nombres, rótulos, opciones y
 * valores que las plantillas de `templates/resultados/admin/`) y lo envía con la Server Action
 * `enviarAdmin`. Sin scripts es un formulario común. Con errores, Django devuelve el formulario con
 * lo enviado y los mensajes junto a cada campo.
 */
import Link from "next/link";
import { useActionState } from "react";

import { AccionesFormulario } from "@/components/acciones-formulario";
import { AvisoCambios } from "@/components/aviso-cambios";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { DateField } from "@/components/date-field";
import { Icono } from "@/components/icono";
import { SesionVencida } from "@/components/sesion-vencida";
import { useSinConexion } from "@/components/sin-conexion";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

import {
  ESTADO_ADMIN_INICIAL,
  type CampoFormulario,
  type EstadoAdmin,
  type Formulario,
} from "./estado";

type Accion = (anterior: EstadoAdmin, datos: FormData) => Promise<EstadoAdmin>;

function texto(valor: CampoFormulario["valor"]): string {
  if (Array.isArray(valor)) return valor[0] ?? "";
  if (typeof valor === "boolean") return "";
  return valor ?? "";
}

function ErrorCampo({ id, errores }: { id: string; errores: string[] }) {
  return (
    <p
      className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
      id={`${id}_error`}
      hidden={errores.length === 0}
    >
      <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
      <span data-texto-error="">{errores.join(" ")}</span>
    </p>
  );
}

/** Un campo de Django con su etiqueta, ayuda y error (como `_campo.html`). */
export function CampoDjango({
  campo,
  prefijo = "id",
  inputMode,
}: {
  campo: CampoFormulario;
  prefijo?: string;
  /** Teclado del teléfono (ui/patrones.md § 3.3): `numeric` en los números sorteados. */
  inputMode?: "numeric" | "decimal";
}) {
  const id = `${prefijo}_${campo.nombre}`;
  const errores = campo.errores ?? [];
  if (campo.tipo === "date") {
    return (
      <DateField
        campo={{
          id,
          nombre: campo.nombre,
          etiqueta: campo.etiqueta,
          valor: texto(campo.valor),
          ayuda: campo.ayuda ?? undefined,
          error: errores.join(" ") || undefined,
        }}
      />
    );
  }
  if (campo.tipo === "checkbox") {
    return (
      <label className="casilla">
        <input type="checkbox" name={campo.nombre} defaultChecked={campo.valor === true} />{" "}
        {campo.etiqueta}
      </label>
    );
  }
  if (campo.tipo === "checkbox-multiple") {
    const elegidos = Array.isArray(campo.valor) ? campo.valor : [];
    return (
      <fieldset
        className={cn("campo", errores.length > 0 && "campo--error")}
        aria-describedby={errores.length ? `${campo.nombre}_error` : undefined}
      >
        <legend>{campo.etiqueta}</legend>
        {/* Como concurso_form.html: la regla de Premio Extra junto a las modalidades. */}
        {(campo.ayuda || campo.nombre === "modalidades") && (
          <p className="ayuda">{campo.ayuda || msg("rot.adm_premio_extra_requiere")}</p>
        )}
        {campo.opciones.map((o) => (
          <label key={o.valor} className="casilla">
            <input
              type="checkbox"
              name={campo.nombre}
              value={o.valor}
              defaultChecked={elegidos.includes(o.valor)}
            />{" "}
            {o.texto}
          </label>
        ))}
        {errores.length > 0 && <ErrorCampo id={campo.nombre} errores={errores} />}
      </fieldset>
    );
  }
  const describe =
    [campo.ayuda && `${id}_ayuda`, errores.length && `${id}_error`].filter(Boolean).join(" ") ||
    undefined;
  const comunes = {
    id,
    name: campo.nombre,
    defaultValue: texto(campo.valor),
    "aria-describedby": describe,
    "aria-invalid": errores.length ? true : undefined,
  };
  return (
    <div
      className={cn("campo flex flex-col gap-1.5", errores.length > 0 && "campo--error")}
      data-campo={campo.nombre}
    >
      <label htmlFor={id} className="font-medium">
        {campo.etiqueta}
      </label>
      {campo.ayuda && (
        <p className="ayuda text-sm text-muted-foreground" id={`${id}_ayuda`}>
          {campo.ayuda}
        </p>
      )}
      {campo.tipo === "select" ? (
        <select {...comunes}>
          {campo.opciones.map((o) => (
            <option key={o.valor} value={o.valor}>
              {o.texto}
            </option>
          ))}
        </select>
      ) : campo.tipo === "textarea" ? (
        <textarea rows={2} {...comunes} />
      ) : (
        <input type="text" autoComplete="off" inputMode={inputMode} {...comunes} />
      )}
      <ErrorCampo id={id} errores={errores} />
    </div>
  );
}

export function FormularioDjango({
  accion,
  formulario,
  boton,
  trabajando,
  cancelar,
  clave,
  csrf,
  siguiente,
  className,
  variante = "principal",
  disposicion = "comun",
  advertencias = [],
  ayudaFinal,
  prefijo = "id",
  avisoCambios = false,
}: {
  accion: Accion;
  formulario: Formulario;
  boton: string;
  trabajando: string;
  cancelar?: string;
  clave?: string;
  csrf: string;
  siguiente: string;
  className?: string;
  variante?: "principal" | "secundario";
  /** Cómo se ubican los campos: uno debajo del otro, los seis números en fila, la tabla de premios
   * por categoría o las confirmaciones de publicar (con sus advertencias). */
  disposicion?: "comun" | "numeros" | "premios" | "publicar";
  advertencias?: string[];
  /** Ayuda debajo del botón (p. ej. `admin.corregir_bloqueantes`). */
  ayudaFinal?: string;
  /** Prefijo de los `id` de los campos: único si hay varios formularios en la página. */
  prefijo?: string;
  /** [005] AC-4.7: avisa de los cambios sin guardar (formularios que editan datos). */
  avisoCambios?: boolean;
}) {
  const [estado, enviar, enviando] = useActionState(accion, ESTADO_ADMIN_INICIAL);
  const { formulario: refFormulario, cortarSiSinConexion, aviso } = useSinConexion();
  // [005] AC-4.2: sin el formulario de la respuesta, sus errores por campo van al mostrado.
  const actual =
    estado.formulario ??
    (estado.porCampo && Object.keys(estado.porCampo).length > 0
      ? {
          ...formulario,
          campos: formulario.campos.map((c) => ({
            ...c,
            errores: estado.porCampo?.[c.nombre] ?? c.errores,
          })),
        }
      : formulario);
  const generales = [...(estado.formulario?.errores ?? []), ...estado.generales].filter(Boolean);
  const formularioHtml = (
    <form
      ref={refFormulario}
      action={enviar}
      onSubmit={cortarSiSinConexion}
      noValidate
      className={cn(
        "my-4 grid gap-4 rounded-card border border-border bg-surface p-4 sm:p-6",
        // twMerge no reconoce los anchos propios (max-w-formulario): el de omisión, solo sin otro.
        className ?? "max-w-xl",
      )}
    >
      {clave && <input type="hidden" name="clave_idempotencia" value={clave} />}
      {aviso}
      {generales.length > 0 && (
        <Callout variante="danger" rol="alert">
          {estado.existente ? (
            <p className="m-0">
              {generales[0]} <Link href={estado.existente.url}>{msg("rot.adm_ir_existente")}</Link>
            </p>
          ) : (
            <ul>
              {generales.map((g) => (
                <li key={g}>{g}</li>
              ))}
            </ul>
          )}
        </Callout>
      )}
      <Campos
        formulario={actual}
        disposicion={disposicion}
        advertencias={advertencias}
        prefijo={prefijo}
      />
      {/* [005] RN-01, RN-02, T075: pie común ("Cancelar" secundario a la izquierda). */}
      <AccionesFormulario cancelar={cancelar}>
        <BotonEnviar variante={variante} trabajando={enviando} textoTrabajando={trabajando}>
          {boton}
        </BotonEnviar>
      </AccionesFormulario>
      {ayudaFinal && <p className="ayuda">{ayudaFinal}</p>}
    </form>
  );
  return (
    <>
      {estado.sesionVencida && (
        <SesionVencida
          pendiente={estado.sesionVencida.pendiente}
          siguiente={siguiente}
          csrf={csrf}
        />
      )}
      {avisoCambios ? (
        <AvisoCambios mensaje={msg("form.salir_sin_guardar")}>{formularioHtml}</AvisoCambios>
      ) : (
        formularioHtml
      )}
    </>
  );
}

function Campos({
  formulario,
  disposicion,
  advertencias,
  prefijo,
}: {
  prefijo: string;
  formulario: Formulario;
  disposicion: "comun" | "numeros" | "premios" | "publicar";
  advertencias: string[];
}) {
  const porNombre = new Map(formulario.campos.map((c) => [c.nombre, c]));
  if (disposicion === "numeros") {
    const numeros = formulario.campos.filter((c) => /^n[1-6]$/.test(c.nombre));
    const resto = formulario.campos.filter((c) => !/^n[1-6]$/.test(c.nombre));
    return (
      <>
        {/* [005] AC-4.1, T076: "Números sorteados" con rótulos "1" a "6", 3 columnas iguales a
            360 px y 6 desde 768 px (como numeros.html). */}
        <fieldset className="campo">
          <legend>{msg("adm.numeros_leyenda")}</legend>
          <p className="ayuda" id="numeros_ayuda">
            {msg("rot.adm_seis_numeros")}
          </p>
          <div className="grid grid-cols-3 gap-3 md:grid-cols-6">
            {numeros.map((c) => (
              <CampoDjango key={c.nombre} campo={c} prefijo={prefijo} inputMode="numeric" />
            ))}
          </div>
        </fieldset>
        {resto.map((c) => (
          <CampoDjango key={c.nombre} campo={c} prefijo={prefijo} />
        ))}
      </>
    );
  }
  if (disposicion === "premios") {
    const enFilas = new Set(formulario.filas.flatMap((f) => f.campos));
    const ganadora = porNombre.get("aciertos_categoria_ganadora");
    const resto = formulario.campos.filter(
      (c) => !enFilas.has(c.nombre) && c.nombre !== "aciertos_categoria_ganadora",
    );
    const encabezados =
      formulario.filas[0]?.campos.map((n) => porNombre.get(n)?.etiqueta ?? n) ?? [];
    return (
      <>
        {ganadora && <CampoDjango campo={ganadora} prefijo={prefijo} />}
        {/* [005] AC-1.1, FR-001: tabla de captura; el campo va en un envoltorio .campo dentro de su
            celda (un <td> con display:grid deja de ser celda, UX-FOR-01). */}
        <table className="apilable captura">
          <caption>{msg("rot.adm_caption_premios")}</caption>
          <thead>
            <tr>
              <th scope="col">{msg("rot.adm_categoria")}</th>
              {encabezados.map((e) => (
                <th key={e} scope="col">
                  {e}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {formulario.filas.map((f) => (
              <tr key={f.codigo}>
                <th scope="row">{f.nombre}</th>
                {f.campos.map((nombre) => {
                  const c = porNombre.get(nombre);
                  if (!c) return <td key={nombre} />;
                  const errores = c.errores ?? [];
                  return (
                    <td key={nombre}>
                      <div className={cn("campo", errores.length > 0 && "campo--error")}>
                        <label htmlFor={`id_${nombre}`}>
                          {f.nombre}: {c.etiqueta}
                        </label>
                        <input
                          type="text"
                          id={`id_${nombre}`}
                          name={nombre}
                          defaultValue={texto(c.valor)}
                          autoComplete="off"
                          inputMode="decimal"
                          aria-describedby={errores.length ? `id_${nombre}_error` : undefined}
                          aria-invalid={errores.length ? true : undefined}
                        />
                        {errores.length > 0 && <ErrorCampo id={`id_${nombre}`} errores={errores} />}
                      </div>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
        {resto.map((c) => (
          <CampoDjango key={c.nombre} campo={c} prefijo={prefijo} />
        ))}
      </>
    );
  }
  if (disposicion === "publicar") {
    const confirmar = porNombre.get("confirmar_advertencias");
    const cotejo = porNombre.get("cotejo");
    return (
      <>
        {advertencias.length > 0 && (
          <>
            <Callout variante="warning" titulo={msg("rot.adm_advertencias")}>
              <ul className="mb-0">
                {advertencias.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            </Callout>
            {confirmar && <CampoDjango campo={confirmar} prefijo={prefijo} />}
          </>
        )}
        {cotejo && <CampoDjango campo={cotejo} prefijo={prefijo} />}
      </>
    );
  }
  return (
    <>
      {formulario.campos.map((c) => (
        <CampoDjango key={c.nombre} campo={c} prefijo={prefijo} />
      ))}
    </>
  );
}
