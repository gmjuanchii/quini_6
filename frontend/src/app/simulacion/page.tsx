/**
 * Simulación en Next.js ([006] HU-01, T024; ui/patrones.md § 5.6): el mismo contenido que
 * `templates/simulaciones/index.html`, con `GET /api/v1/simulacion/`. Componente de servidor
 * (pantalla pública; solo `Casilleros` en el cliente): formulario GET común, sin reglas en
 * TypeScript; Django valida y simula (R-01, R-09).
 *
 * Sin consulta → solo el formulario. Con una consulta válida → los campos en dos dígitos, el resumen
 * y la primera página de premios. Con `422` → el formulario con lo que trae la dirección y los
 * errores de `errores[]` (`campo`, `mensaje`) con el mismo marcado que la plantilla ([006] T039,
 * AC-3.1 a AC-3.7): resumen arriba, líneas debajo de la rejilla y los de fecha junto a su campo.
 * "Período (opcional)" con "Fecha desde" y "Fecha hasta" ([006] T043); sus valores, con
 * `valorDeFecha` (sin consulta, vacías; con `422`, las fechas válidas en `AAAA-MM-DD`).
 * [006] T048 (HU-05): "Premios" con `BarraResultados` y `Pagination` (enlaces con la consulta
 * normalizada y `#premios`), y `noindex` con una consulta en la dirección (R-08).
 * Rediseño (interface-design, 15/12/2026): paleta "papel, birome y resaltador" con
 * `.pagina-simulacion` y la boleta de 6 casilleros; estilos en ui/simulacion.css.
 * 16/12/2026 (a pedido del responsable): foco inicial y avance entre casilleros (`Casilleros`, el
 * único JavaScript propio) y, con una consulta, "Simular otra combinación" antes de "Simular".
 */
import type { Metadata } from "next";
import { preload } from "react-dom";

import { apiServidor } from "@/api/servidor";
import { Callout } from "@/components/callout";
import { PageHeader } from "@/components/page-header";
import { boton } from "@/components/ui/variantes";
import { dosDigitos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import type { Problema } from "@/lib/acciones";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import {
  CAMPOS_VACIOS,
  CombinacionCampos,
  erroresEnOrden,
  ResumenErrores,
  type CampoNumero,
} from "./_componentes/combinacion-campos";
import { Casilleros } from "./_componentes/casilleros";
import { hayConsulta, parametrosDeConsulta } from "./_componentes/consulta";
import { PeriodoCampos, valorDeFecha } from "./_componentes/periodo-campos";
import { ResumenSimulacion } from "./_componentes/resumen-simulacion";
import { mensajeVacio, TablaPremios } from "./_componentes/tabla-premios";

type Busqueda = Promise<Record<string, string | string[] | undefined>>;

/** R-08: con una consulta en la dirección (válida o con errores), `noindex`; sin ella, indexable. */
export async function generateMetadata({
  searchParams,
}: {
  searchParams: Busqueda;
}): Promise<Metadata> {
  const titulo = { title: msg("sim.titulo") };
  return hayConsulta(await searchParams) ? { ...titulo, robots: { index: false } } : titulo;
}

const PARAMETROS = ["n1", "n2", "n3", "n4", "n5", "n6", "desde", "hasta", "pagina"] as const;

function uno(valor: string | string[] | undefined): string | undefined {
  return Array.isArray(valor) ? valor[0] : valor;
}

export default async function Simulacion({ searchParams }: { searchParams: Busqueda }) {
  const sp = await searchParams;
  // Tipografía de las cifras (ui/papel.css), precargada como en templates/simulaciones/index.html.
  preload("/static/fuentes/archivo-latin.woff2", {
    as: "font",
    type: "font/woff2",
    crossOrigin: "anonymous",
  });
  const query = Object.fromEntries(
    PARAMETROS.flatMap((p) => {
      const valor = uno(sp[p]);
      return valor === undefined ? [] : [[p, valor]];
    }),
  );
  const api = await apiServidor();
  const { data, error, response } = await api.GET("/api/v1/simulacion/", { params: { query } });
  const invalida = response.status === 422;
  if (!invalida) await verificarRespuesta(response);
  if (!data && !invalida) throw new Error("La API de simulación no respondió");

  const conConsulta = hayConsulta(sp);
  const consulta = data?.consulta ?? null;
  const errores = invalida ? erroresEnOrden((error as Problema | undefined)?.errores ?? []) : [];
  const errorDe = new Map(errores.map((e) => [e.campo, e.mensaje]));
  const campos: CampoNumero[] = consulta
    ? consulta.numeros.map((n, i) => ({ nombre: `n${i + 1}`, valor: dosDigitos(n) }))
    : CAMPOS_VACIOS.map((c) => ({
        ...c,
        valor: uno(sp[c.nombre]) ?? "",
        error: errorDe.get(c.nombre),
      }));
  const fecha = (nombre: "desde" | "hasta") => ({
    nombre,
    valor: valorDeFecha({ nombre, consulta, direccion: uno(sp[nombre]), conErrores: invalida }),
    error: errorDe.get(nombre),
  });

  return (
    <div className="pagina-simulacion" data-simulacion="">
      <PageHeader conRuta={false} niveles={[{ texto: msg("sim.titulo") }]} />
      <p className="sim-bajada">{msg("sim.bajada")}</p>
      <Callout variante="info" texto={msg("sim.leyenda")} className="sim-leyenda" />

      <form
        method="get"
        action="/simulacion/"
        className="sim-boleta"
        noValidate
        data-trabajando=""
        data-formulario-simulacion=""
        data-foco-inicial={conConsulta ? undefined : ""}
      >
        <ResumenErrores errores={errores} />
        <div className="sim-boleta__campos">
          <CombinacionCampos campos={campos} />
          <PeriodoCampos desde={fecha("desde")} hasta={fecha("hasta")} />
        </div>
        <div className="sim-boleta__accion">
          {/* 16/12/2026: con una consulta, vuelve a /simulacion/ vacía (carga completa, como Django). */}
          {conConsulta ? (
            <a
              href="/simulacion/"
              data-variante="secundario"
              className={cn(boton({ variante: "secundario" }), "w-full md:w-auto")}
            >
              <span>{msg("sim.otra_combinacion")}</span>
            </a>
          ) : null}
          <button
            type="submit"
            data-variante="principal"
            className={cn(boton({ variante: "principal" }), "w-full md:w-auto")}
            data-texto-trabajando={msg("sim.simulando")}
          >
            <span data-texto-boton="">{msg("sim.simular")}</span>
          </button>
        </div>
      </form>
      {/* Remonta al pasar de vacía a con consulta, para decidir de nuevo el foco inicial. */}
      <Casilleros key={conConsulta ? "consulta" : "vacia"} />

      {consulta && data?.resumen && data.premios ? (
        <>
          <ResumenSimulacion combinacion={consulta.combinacion} resumen={data.resumen} />
          <TablaPremios
            premios={data.premios.elementos}
            pagina={data.premios}
            parametros={parametrosDeConsulta(consulta)}
            mensajeVacio={mensajeVacio(data.resumen)}
          />
        </>
      ) : null}
    </div>
  );
}
