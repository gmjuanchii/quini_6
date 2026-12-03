/**
 * Una carga en Next.js ([004] FR-007, FR-017, AC-1.2, AC-1.3, FR-027): el mismo contenido que
 * `templates/cargas/carga.html` en sus tres estados, con `GET /api/v1/admin/cargas/{id}/`. En
 * revisión: "Todavía no se guardó nada…", un `ResumenArchivo` por archivo y "Cargar archivos". En
 * curso: el avance por archivo (sondeo de 3 s con scripts; sin scripts, al recargar). Terminada: el
 * resumen final. Una revisión vencida o de otra sesión → 404, como Django.
 */
import type { Metadata } from "next";

import { apiServidor } from "@/api/servidor";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { ResumenArchivo } from "@/components/resumen-archivo";
import { PageHeader } from "@/components/page-header";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { msg, msgCantidad } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { cn } from "@/lib/utils";

import { RefrescoCarga } from "../_componentes/refresco-carga";
import { confirmarCarga } from "../acciones";

export const metadata: Metadata = { title: msg("carga.titulo") };

function uno(valor: string | string[] | undefined): string | undefined {
  return Array.isArray(valor) ? valor[0] : valor;
}

export default async function Carga({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const { id: texto } = await params;
  const id = Number(texto);
  const sp = await searchParams;
  const api = await apiServidor();
  const respuesta = await api.GET("/api/v1/admin/cargas/{id}/", {
    params: {
      path: { id },
      query: { archivo: uno(sp.archivo) ?? "", pagina: uno(sp.pagina) ?? "1" },
    },
  });
  await verificarRespuesta(respuesta.response);
  if (!respuesta.data) throw new Error("La API de cargas no respondió");
  const carga = respuesta.data;
  const enCurso = carga.estado === "EN_CURSO";
  const avance = carga.avance ?? {
    procesados: carga.archivos.filter((a) => "resultado" in a && a.resultado).length,
    total: carga.archivos.length,
  };

  return (
    <>
      {/* [005] T111, UX-NAV-04: PageHeader con "← Cargar sorteo", como cargas/carga.html. */}
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
          { texto: msg("carga.titulo"), href: "/administracion/cargas/" },
          { texto: carga.titulo },
        ]}
      />
      {carga.estado === "EN_REVISION" ? (
        <>
          <Callout variante="info" texto={msg("carga.sin_guardar")} />
          <h2 className="visualmente-oculto">{msg("carga.elegidos")}</h2>
          <div className="flex flex-col gap-4">
            {carga.archivos.map((a) => (
              <ResumenArchivo key={a.orden} archivo={a} />
            ))}
          </div>
          <form action={confirmarCarga.bind(null, carga.id)} className="m-0">
            <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
            <BotonEnviar textoTrabajando={msg("form.trabajando_cargar")}>
              {msg("carga.confirmar")}
            </BotonEnviar>
          </form>
        </>
      ) : (
        <div
          id="avance-carga"
          className="flex flex-col gap-4"
          data-en-curso={enCurso ? "1" : undefined}
        >
          {enCurso && <RefrescoCarga id={carga.id} procesados={avance.procesados} />}
          <div
            className={cn(
              "flex min-h-20 flex-col gap-2 rounded-card border-l-4 bg-surface p-4 shadow-1",
              enCurso ? "border-primary" : "border-border",
            )}
            role="status"
            aria-live="polite"
          >
            <p className="m-0 flex items-center gap-2 font-semibold">
              <Icono
                nombre={enCurso ? "loader-circle" : "circle-check"}
                className={cn("size-4 shrink-0", enCurso && "motion-safe:animate-spin")}
              />
              <span>{carga.estado_texto}</span>
            </p>
            <p id="avance-carga-texto" className="m-0">
              {msgCantidad("carga.avance", avance.total, {
                procesados: avance.procesados,
                total: avance.total,
              })}
            </p>
            <progress
              className="barra-avance h-3 w-full accent-primary"
              value={avance.procesados}
              max={avance.total}
              aria-labelledby="avance-carga-texto"
            />
          </div>
          <div className="flex flex-col gap-4">
            {carga.archivos
              .filter((a) => "resultado" in a && a.resultado)
              .map((a) => (
                <ResumenArchivo key={a.orden} archivo={a} />
              ))}
          </div>
        </div>
      )}
    </>
  );
}
