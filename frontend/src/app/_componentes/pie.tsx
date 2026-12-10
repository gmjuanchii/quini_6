/** Pie ([003] AC-10.2): texto legal (14 px, contraste ≥ 4,5:1), como Django. El selector de tema
 * pasó al menú del encabezado (menu-ajustes.tsx, 09/12/2026). */
import { msg } from "@/lib/mensajes";

export function Pie() {
  return (
    <footer className="mt-12 border-t border-border bg-surface">
      <div className="contenedor flex flex-col gap-4 py-6">
        <p className="m-0 text-sm text-muted-foreground" data-pie-legal="">
          {msg("pie.legal")}
        </p>
      </div>
    </footer>
  );
}
