/**
 * PageHeader ([005] RN-08, R-20, R-21, AC-6.1, AC-8.1, contracts/componentes.md § 1): componente de
 * servidor con el mismo marcado que `templates/ui/_encabezado_pagina.html`. Ruta (con `conRuta`) →
 * "Volver" al nivel anterior con su nombre → `h1` (= último nivel) con la insignia al lado → datos en
 * línea → acciones (a la derecha desde 768 px; debajo y a todo el ancho por debajo). La ruta y
 * "Volver" salen de la misma lista de niveles: no pueden discrepar. Con `conTitulo={false}` (las
 * confirmaciones, ui/patrones.md § 3.5) solo dibuja la ruta y "Volver": el `h1` es la pregunta de
 * `Confirmacion`.
 */
import Link from "next/link";
import type { ReactNode } from "react";

import { sinFlecha } from "@/components/back-link";
import { Icono } from "@/components/icono";
import { ListaDatos, type Dato } from "@/components/lista-datos";
import { msg } from "@/lib/mensajes";

export type Nivel = { texto: string; href?: string };

export function PageHeader({
  niveles,
  conRuta = true,
  conTitulo = true,
  insignia,
  datos,
  acciones,
}: {
  niveles: Nivel[];
  conRuta?: boolean;
  conTitulo?: boolean;
  insignia?: ReactNode;
  datos?: Dato[];
  acciones?: ReactNode;
}) {
  const titulo = niveles.at(-1)?.texto ?? "";
  const anterior = niveles.length > 1 ? niveles.at(-2) : undefined;
  return (
    <div className="encabezado-pagina" data-encabezado-pagina="">
      {conRuta ? (
        <nav aria-label={msg("nav.ruta")} className="ruta-navegacion text-sm">
          <ol>
            {niveles.map((nivel, i) => (
              <li key={`${i}-${nivel.texto}`}>
                {nivel.href && i < niveles.length - 1 ? (
                  <>
                    <Link
                      href={nivel.href}
                      className="text-primary underline-offset-2 hover:underline focus-visible:underline"
                    >
                      {nivel.texto}
                    </Link>
                    <span aria-hidden="true" className="text-muted-foreground">
                      ›
                    </span>
                  </>
                ) : (
                  <span aria-current="page" className="font-medium text-foreground">
                    {nivel.texto}
                  </span>
                )}
              </li>
            ))}
          </ol>
        </nav>
      ) : null}
      {anterior?.href ? (
        <p className="m-0">
          <Link
            data-volver=""
            href={anterior.href}
            className="inline-flex min-h-control items-center gap-1.5 rounded-control font-medium text-primary no-underline hover:underline focus-visible:underline"
          >
            <Icono nombre="arrow-left" className="size-4 shrink-0" />
            <span>{sinFlecha(anterior.texto)}</span>
          </Link>
        </p>
      ) : null}
      {conTitulo ? (
        <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
          <div className="flex min-w-0 flex-col gap-2">
            <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
              <h1 className="m-0 max-w-full min-w-0 break-words">{titulo}</h1>
              {insignia}
            </div>
            {datos && datos.length > 0 ? <ListaDatos datos={datos} enLinea /> : null}
          </div>
          {acciones ? (
            <div className="flex flex-col gap-2 md:flex-row md:flex-wrap md:justify-end">
              {acciones}
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
