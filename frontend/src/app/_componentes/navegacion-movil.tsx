"use client";

/**
 * Botón "Menú" del NavBar ([003] AC-5.4, [005] R-13; ui/patrones.md § 4.2, 09/12/2026): se ve en
 * todos los anchos. Por debajo de 1024 px despliega las secciones, la cuenta, el tema y la ayuda;
 * desde 1024 px, solo el panel de tema y ayuda. Escape lo cierra y devuelve el foco al botón; un clic
 * afuera lo cierra. Sin scripts, todo queda visible y el botón no se muestra (NFR-007,
 * componentes.md § 4). Mismo comportamiento que `navegacion` de static/js/ui.js.
 */
import { useEffect, useRef, useState, type ReactNode } from "react";

import { Icono } from "@/components/icono";
import { boton } from "@/components/ui/variantes";
import { cn } from "@/lib/utils";

export function NavegacionMovil({
  logotipo,
  textoMenu,
  etiquetaNavegacion,
  ajustes,
  children,
}: {
  logotipo: ReactNode;
  textoMenu: string;
  etiquetaNavegacion: string;
  ajustes: ReactNode;
  children: ReactNode;
}) {
  const [abierto, setAbierto] = useState(false);
  const raiz = useRef<HTMLDivElement>(null);
  const botonRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!abierto) return;
    const afuera = (e: MouseEvent) => {
      if (raiz.current && !raiz.current.contains(e.target as Node)) setAbierto(false);
    };
    document.addEventListener("click", afuera);
    return () => document.removeEventListener("click", afuera);
  }, [abierto]);

  return (
    <div
      ref={raiz}
      className="contenedor-encabezado relative flex min-h-16 flex-wrap items-center gap-x-6 gap-y-2 py-2"
      onKeyDown={(e) => {
        if (e.key === "Escape" && abierto) {
          setAbierto(false);
          botonRef.current?.focus();
        }
      }}
    >
      {logotipo}
      <nav
        id="nav-principal"
        aria-label={etiquetaNavegacion}
        className="nav-q order-1 w-full lg:order-none lg:flex lg:w-auto lg:flex-1 lg:flex-wrap lg:items-center lg:gap-6"
        data-abierta={abierto ? "" : undefined}
      >
        {children}
      </nav>
      <button
        data-variante="secundario"
        ref={botonRef}
        type="button"
        data-boton-menu=""
        className={cn("solo-con-scripts", boton({ variante: "secundario" }), "ml-auto lg:ml-0")}
        aria-controls="nav-principal menu-ajustes"
        aria-expanded={abierto}
        onClick={() => setAbierto((a) => !a)}
      >
        <Icono nombre={abierto ? "x" : "menu"} />
        <span>{textoMenu}</span>
      </button>
      <div
        id="menu-ajustes"
        className="menu-ajustes order-2 lg:order-none"
        data-abierto={abierto ? "" : undefined}
      >
        {ajustes}
      </div>
    </div>
  );
}
