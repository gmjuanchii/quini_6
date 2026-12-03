/**
 * Cargando ([005] AC-2.8, FR-029, ui/patrones.md § 3.6): marcador de carga común, componente de
 * servidor. `role="status"`, icono `loader-circle` decorativo que gira solo con `motion-safe` y el
 * texto `gral.cargando`; sin esqueletos. Lo muestra `IndicadorNavegacion` mientras llega la pantalla
 * siguiente (nunca un `loading.tsx`, R-23).
 */
import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";

export function Cargando() {
  return (
    <div
      role="status"
      className="mb-4 flex items-center gap-2 text-muted-foreground"
      data-cargando=""
    >
      <Icono nombre="loader-circle" className="size-5 shrink-0 motion-safe:animate-spin" />
      <span>{msg("gral.cargando")}</span>
    </div>
  );
}
