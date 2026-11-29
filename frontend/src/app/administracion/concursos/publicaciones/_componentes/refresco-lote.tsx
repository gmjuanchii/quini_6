"use client";

/**
 * [004] AC-8.5, AC-8.10, R-24: mientras el lote está En curso, TanStack Query pide
 * `GET /api/v1/admin/sorteos/publicaciones/{id}/` cada 3 s (como el fragmento de Django con HTMX) y,
 * cuando cambia el avance o el lote termina, vuelve a dibujar la página. Sin scripts, se actualiza
 * al recargar.
 */
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { apiNavegador } from "@/api/navegador";
import { INTERVALO_AVANCE_MS } from "@/components/progress-panel";

export function RefrescoLote({ id, procesados }: { id: number; procesados: number }) {
  const router = useRouter();
  const { data } = useQuery({
    queryKey: ["lote", id],
    queryFn: async () => {
      const { data: lote, error } = await apiNavegador.GET(
        "/api/v1/admin/sorteos/publicaciones/{id}/",
        { params: { path: { id } } },
      );
      if (!lote) throw error ?? new Error("Sin datos del lote");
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
