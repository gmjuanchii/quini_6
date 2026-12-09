"use client";

/**
 * Filtros de Estadísticas ([001] US6; [003] AC-7.1 a AC-7.4, AC-7.6, FR-010 a FR-013, FR-033): el
 * mismo formulario GET que `templates/estadisticas/index.html` (funciona sin scripts). Con scripts,
 * valida antes de enviar con los mismos textos del catálogo (`validarPeriodo`): fechas, "Hasta" no anterior a
 * "Desde" y número entre 00 y 45; si hay errores no envía, los muestra junto a cada campo, resume
 * cuántos son y lleva el foco al primero. Django repite toda la validación.
 *
 * Rediseño (prototipo/interface-design, 08/12/2026): el formulario envuelve la "mesa" como en
 * Django: la franja del período, la hoja (`cabeza`, la ficha con `resultado` y `children`: el
 * gráfico o el estado vacío) y la planilla (`tabla`). Estilos en ui/estadisticas.css.
 */
import { useRef, useState, type FormEvent, type ReactNode } from "react";

import { Callout } from "@/components/callout";
import { DateRangePicker, type AtajoPeriodo } from "@/components/date-range-picker";
import { Icono } from "@/components/icono";
import { Button } from "@/components/ui/button";
import { validarPeriodo } from "@/lib/esquemas/periodo";
import { analizarFecha } from "@/lib/fechas";
import { msg, msgCantidad } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

type Errores = Partial<Record<"desde" | "hasta" | "numero", string>>;

/** [003] AC-7.6: número de 00 a 45 (mismo texto que la regla `rango_00_45` de Django). */
export function errorDeNumero(valor: string): string | undefined {
  const texto = valor.trim();
  if (!texto) return undefined;
  return /^\d{1,2}$/.test(texto) && Number(texto) <= 45 ? undefined : msg("jugada.fuera_de_rango");
}

function validar(form: HTMLFormElement): Errores {
  const datos = new FormData(form);
  const desde = String(datos.get("desde") ?? "");
  const hasta = String(datos.get("hasta") ?? "");
  const errores: Errores = {};
  // En Estadísticas el período es opcional: solo se valida lo escrito.
  for (const [campo, valor] of [
    ["desde", desde],
    ["hasta", hasta],
  ] as const) {
    if (valor && analizarFecha(valor).estado !== "valida") {
      const e = validarPeriodo({ inicio: valor, fin: valor }, { finFutura: false });
      errores[campo] = e.inicio ?? e.fin;
    }
  }
  if (!errores.desde && !errores.hasta && desde && hasta) {
    errores.hasta = validarPeriodo({ inicio: desde, fin: hasta }, { finFutura: false }).fin;
  }
  const numero = errorDeNumero(String(datos.get("numero") ?? ""));
  if (numero) errores.numero = numero;
  return Object.fromEntries(Object.entries(errores).filter(([, v]) => v)) as Errores;
}

export function FormularioEstadisticas({
  modalidades,
  modalidad,
  desde,
  hasta,
  numero,
  errores: erroresServidor,
  atajos,
  hrefAtajo,
  ocultos,
  cabeza,
  panel,
  resultado,
  tabla,
  children,
}: {
  modalidades: { valor: string; nombre: string }[];
  modalidad: string;
  desde: string;
  hasta: string;
  numero: string;
  errores: Errores;
  atajos: AtajoPeriodo[];
  hrefAtajo: Record<string, string>;
  ocultos: Record<string, string>;
  cabeza?: ReactNode;
  /** Rediseño (08/12/2026): premios del período y evolución, entre el período y la mesa. */
  panel?: ReactNode;
  resultado?: ReactNode;
  tabla?: ReactNode;
  children: ReactNode;
}) {
  const formulario = useRef<HTMLFormElement>(null);
  const [errores, setErrores] = useState<Errores>(erroresServidor);
  const [cantidad, setCantidad] = useState(0);
  const [enviando, setEnviando] = useState(false);

  const alEnviar = (e: FormEvent<HTMLFormElement>) => {
    const encontrados = validar(e.currentTarget);
    const n = Object.keys(encontrados).length;
    if (n === 0) {
      setEnviando(true);
      return; // GET común: Django y la página repiten la consulta
    }
    e.preventDefault();
    setErrores(encontrados);
    setCantidad(n);
    const primero = (["desde", "hasta", "numero"] as const).find((c) => encontrados[c]);
    e.currentTarget.querySelector<HTMLElement>(`[name="${primero}"]`)?.focus();
  };

  const alSalir = (campo: keyof Errores) => {
    if (!formulario.current) return;
    const todos = validar(formulario.current);
    setErrores((actuales) => ({ ...actuales, [campo]: todos[campo] }));
  };

  return (
    <form
      ref={formulario}
      method="get"
      action="/estadisticas/"
      noValidate
      onSubmit={alEnviar}
      onBlur={(e) => {
        const nombre = (e.target as HTMLElement).getAttribute("name");
        if (nombre === "desde" || nombre === "hasta" || nombre === "numero") alSalir(nombre);
      }}
      className="est-consulta"
    >
      {cantidad > 0 && (
        <Callout variante="danger" rol="alert" texto={msgCantidad("form.no_avanza", cantidad)} />
      )}
      {/* [005] AC-7.3, T125: el período es un grupo con su propio "Aplicar", en la misma línea
          base desde 768 px (como templates/estadisticas/index.html). */}
      <fieldset className="est-periodo" data-grupo-periodo="">
        <legend className="est-rotulo">{msg("est.periodo")}</legend>
        <div className="est-periodo__campos">
          <div className="campo flex min-w-0 flex-col gap-1.5">
            <label htmlFor="est-modalidad" className="font-medium">
              {msg("rot.modalidad")}
            </label>
            <select
              id="est-modalidad"
              name="modalidad"
              defaultValue={modalidad}
              className="min-h-control"
            >
              {modalidades.map((m) => (
                <option key={m.valor} value={m.valor}>
                  {m.nombre}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <DateRangePicker
              leyenda={msg("fecha.periodo")}
              desde={{
                id: "est-desde",
                nombre: "desde",
                etiqueta: msg("rot.desde"),
                valor: desde,
                error: errores.desde,
              }}
              hasta={{
                id: "est-hasta",
                nombre: "hasta",
                etiqueta: msg("rot.hasta"),
                valor: hasta,
                error: errores.hasta,
              }}
              atajos={atajos}
              hrefAtajo={(c) => hrefAtajo[c] ?? `?atajo=${c}`}
            />
          </div>
          <div className="est-periodo__aplicar">
            <Button
              type="submit"
              variante="secundario"
              trabajando={enviando}
              textoTrabajando={msg("form.trabajando_consultar")}
            >
              {msg("est.aplicar")}
            </Button>
          </div>
        </div>
        <p className="est-nota">{msg("est.ayuda_periodo")}</p>
      </fieldset>

      {panel}

      <div className="est-mesa">
        <div className="est-hoja" id="frecuencias">
          {cabeza}
          {/* AC-7.4: "Consultar un número", separado del período; al lado, la bolilla consultada. */}
          <div className="est-ficha">
            <fieldset className="est-ficha__consulta" data-consultar-numero="">
              <legend className="est-rotulo">{msg("est.consultar_numero")}</legend>
              <div
                className={cn("campo flex flex-col gap-1.5", errores.numero && "campo--error")}
                data-campo="numero"
              >
                <label htmlFor="est-numero" className="font-medium">
                  {msg("rot.numero")}
                </label>
                <div className="est-ficha__fila">
                  <input
                    type="text"
                    id="est-numero"
                    name="numero"
                    inputMode="numeric"
                    maxLength={2}
                    autoComplete="off"
                    defaultValue={numero}
                    className="est-numero cifras"
                    aria-describedby={`est-numero_ayuda${errores.numero ? " est-numero_error" : ""}`}
                    aria-invalid={errores.numero ? true : undefined}
                    onKeyDown={(e) => {
                      // 09/12/2026: Enter consulta (no aplica el período) y vuelve a la hoja.
                      if (e.key !== "Enter") return;
                      const boton = document.getElementById("est-consultar");
                      if (!(boton instanceof HTMLButtonElement)) return;
                      e.preventDefault();
                      e.currentTarget.form?.requestSubmit(boton);
                    }}
                  />
                  <Button
                    type="submit"
                    id="est-consultar"
                    formAction="/estadisticas/#frecuencias"
                    icono="chart-column"
                    trabajando={enviando}
                    textoTrabajando={msg("form.trabajando_consultar")}
                  >
                    {msg("rot.consultar")}
                  </Button>
                </div>
                <p className="ayuda m-0 text-sm text-muted-foreground" id="est-numero_ayuda">
                  {msg("est.numero_ayuda")}
                </p>
                <p
                  className="error m-0 flex items-start gap-1.5 text-sm font-medium text-danger-text"
                  id="est-numero_error"
                  hidden={!errores.numero}
                >
                  <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
                  <span data-texto-error="">{errores.numero}</span>
                </p>
              </div>
            </fieldset>
            {resultado}
          </div>
          {children}
        </div>
        {tabla}
      </div>
      {Object.entries(ocultos).map(([nombre, valor]) => (
        <input key={nombre} type="hidden" name={nombre} value={valor} />
      ))}
    </form>
  );
}
