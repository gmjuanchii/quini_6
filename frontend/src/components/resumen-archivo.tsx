/**
 * ResumenArchivo ([004] AC-1.2, AC-1.3, AC-5.4, NFR-002, contracts/componentes.md § 1): componente
 * de servidor con el mismo marcado que `templates/ui/_resumen_archivo.html`. Una tarjeta por archivo
 * con `<h3>`, la insignia del resultado (texto + icono + color), la versión, las filas, los sorteos y
 * los cuatro conteos en una lista de definición; "Errores por fila" en una tabla paginada de a 25
 * (`?archivo=&pagina=`) y "Advertencias" en una lista; en el resumen final, el resultado por sorteo
 * y el enlace "Descargar <nombre>" (la descarga siempre la atiende Django).
 */
import type { components } from "@/api/esquema";
import { Icono, type NombreIcono } from "@/components/icono";
import { Pagination } from "@/components/pagination";
import { insignia } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export type ArchivoCarga =
  components["schemas"]["ArchivoRevisionDTO"] | components["schemas"]["ArchivoResultadoDTO"];

type Variante = "info" | "success" | "warning" | "danger" | "neutral";

const ICONOS: Record<Variante, NombreIcono> = {
  success: "circle-check",
  warning: "triangle-alert",
  danger: "circle-x",
  neutral: "info",
  info: "info",
};

function esResultado(a: ArchivoCarga): a is components["schemas"]["ArchivoResultadoDTO"] {
  return "resultado" in a && Boolean((a as { resultado?: string }).resultado);
}

function Dato({ rotulo, valor }: { rotulo: string; valor: string | number }) {
  return (
    <div>
      <dt className="text-sm text-muted-foreground">{rotulo}</dt>
      <dd className="cifras m-0 font-medium">{valor}</dd>
    </div>
  );
}

export function ResumenArchivo({ archivo }: { archivo: ArchivoCarga }) {
  const variante = archivo.insignia_variante as Variante;
  const final = esResultado(archivo) ? archivo : null;
  const titulo = `archivo-${archivo.orden}`;
  return (
    <section
      className="flex flex-col gap-4 rounded-card border border-border bg-surface p-4 shadow-1 sm:p-6"
      aria-labelledby={titulo}
      data-resumen-archivo={archivo.orden}
    >
      <div className="flex flex-wrap items-center gap-3">
        <h3 id={titulo} className="m-0 min-w-0 text-lg font-semibold break-all">
          {archivo.nombre}
        </h3>
        <span className={insignia({ variante })} data-insignia-archivo="">
          <Icono nombre={ICONOS[variante] ?? "info"} className="size-4 shrink-0" />
          <span>{archivo.insignia_texto}</span>
        </span>
      </div>
      {archivo.motivo_texto && (
        <p className="m-0 font-medium text-danger-text" data-motivo-archivo="">
          {archivo.motivo_texto}
        </p>
      )}
      <dl className="m-0 grid grid-cols-2 gap-x-4 gap-y-2 sm:grid-cols-4">
        <Dato rotulo={msg("carga.col_version")} valor={archivo.version_contrato || "—"} />
        <Dato rotulo={msg("carga.col_filas")} valor={archivo.filas ?? "—"} />
        <Dato rotulo={msg("carga.col_sorteos")} valor={archivo.sorteos ?? "—"} />
        <Dato rotulo={msg("carga.col_crear")} valor={archivo.crear} />
        <Dato rotulo={msg("carga.col_reemplazar")} valor={archivo.reemplazar} />
        <Dato rotulo={msg("carga.col_sin_cambios")} valor={archivo.sin_cambios} />
        <Dato rotulo={msg("carga.col_no_cargar")} valor={archivo.no_cargar} />
      </dl>
      {archivo.errores.total > 0 && (
        <div className="flex flex-col gap-2">
          <h4 className="m-0 font-semibold">{msg("carga.errores_fila")}</h4>
          <table className="apilable">
            <caption className="visualmente-oculto">
              {msg("carga.errores_fila")}: {archivo.nombre}
            </caption>
            <thead>
              <tr>
                <th scope="col" className="px-3 py-2 text-left">
                  {msg("rot.adm_motivo")}
                </th>
              </tr>
            </thead>
            <tbody>
              {archivo.errores.elementos.map((e, i) => (
                <tr key={`${e.fila}-${i}`}>
                  <td data-rotulo={msg("rot.adm_motivo")} className="px-3 py-2">
                    {e.texto}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pagination
            pagina={archivo.errores.pagina}
            paginas={archivo.errores.paginas}
            parametros={{ archivo: String(archivo.orden) }}
          />
        </div>
      )}
      {archivo.advertencias.length > 0 && (
        <div className="flex flex-col gap-2">
          <h4 className="m-0 font-semibold">{msg("carga.advertencias")}</h4>
          <ul className="m-0 flex flex-col gap-1 pl-5">
            {archivo.advertencias.map((a, i) => (
              <li key={`${a.codigo}-${i}`}>
                {a.sorteo ? `${msg("rot.numero_sorteo", { numero: a.sorteo })}: ` : ""}
                {a.texto}
              </li>
            ))}
          </ul>
        </div>
      )}
      {archivo.sorteos_detalle.length > 0 && (
        <div className="flex flex-col gap-2">
          <h4 className="m-0 font-semibold">{msg("carga.col_sorteos")}</h4>
          <ul className="m-0 flex flex-col gap-1 pl-5" data-sorteos-archivo="">
            {archivo.sorteos_detalle.map((s) => (
              <li key={s.numero}>
                <span className="cifras font-medium">
                  {msg("rot.numero_sorteo", { numero: s.numero })}
                </span>
                : {s.resultado_texto}
                {s.motivo_texto ? ` — ${s.motivo_texto}` : ""}
              </li>
            ))}
          </ul>
        </div>
      )}
      {final && (
        <p className="m-0">
          <a
            href={final.descarga}
            className="inline-flex min-h-control items-center gap-1.5 font-medium text-primary"
            download
          >
            <Icono nombre="download" className="size-4 shrink-0" />
            <span>{msg("carga.descargar", { nombre: archivo.nombre })}</span>
          </a>
        </p>
      )}
    </section>
  );
}
