"use client";
/**
 * IndicadorNavegacion ([005] AC-2.8, FR-029, R-23): mientras una navegación del cliente está
 * pendiente dibuja el marcador común (`marcador`, `Cargando` ya dibujado en el servidor: no suma el
 * catálogo de textos al JavaScript); se oculta al cambiar la dirección. Inactivo no dibuja nada. No
 * envuelve el contenido: la carga inicial, la recarga y la navegación sin scripts llegan completas.
 */
import { usePathname, useSearchParams } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";

import { alEmpezarNavegacion } from "@/lib/navegacion-cliente";

export function IndicadorNavegacion({ marcador }: { marcador: ReactNode }) {
  const [pendiente, setPendiente] = useState(false);
  const ruta = usePathname();
  const busqueda = useSearchParams();
  const direccion = `${ruta}?${busqueda.toString()}`;
  const [vista, setVista] = useState(direccion);

  // Al cambiar la dirección, la navegación terminó (estado derivado, sin efecto).
  if (vista !== direccion) {
    setVista(direccion);
    setPendiente(false);
  }

  useEffect(() => alEmpezarNavegacion(() => setPendiente(true)), []);

  return pendiente ? marcador : null;
}
