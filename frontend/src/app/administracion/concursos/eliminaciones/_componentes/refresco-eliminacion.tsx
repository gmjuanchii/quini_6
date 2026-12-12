"use client";

/**
 * [004] HU-10, AC-10.5: mientras la eliminación está En curso, TanStack Query pide
 * `GET /api/v1/admin/sorteos/eliminaciones/{id}/` cada 3 s (como el fragmento de Django con HTMX) y,
 * cuando cambia el avance o termina, vuelve a dibujar la página. Sin scripts, se actualiza al
 * recargar.
 */
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { apiNavegador } from "@/api/navegador";
import { INTERVALO_AVANCE_MS } from "@/components/progress-panel";

export function RefrescoEliminacion({ id, procesados }: { id: number; procesados: number }) {
  const router = useRouter();
  const { data } = useQuery({
    queryKey: ["eliminacion", id],
    queryFn: async () => {
      const { data: lote, error } = await apiNavegador.GET(
        "/api/v1/admin/sorteos/eliminaciones/{id}/",
        { params: { path: { id } } },
      );
      if (!lote) throw error ?? new Error("Sin datos de la eliminación");
      return lote;
    },
    refetchInterval: (q) => (q.state.data?.estado === "TERMINADA" ? false : INTERVALO_AVANCE_MS),
  });

  useEffect(() => {
    if (!data) return;
    if (data.estado !== "EN_CURSO" || data.avance.procesados !== procesados) router.refresh();
  }, [data, procesados, router]);

  return null;
}
