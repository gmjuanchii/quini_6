"use client";

/**
 * [004] FR-017, R-07: mientras la carga está En curso, TanStack Query pide
 * `GET /api/v1/admin/cargas/{id}/` cada 3 s (como el fragmento de Django con HTMX) y, cuando cambia
 * la cantidad de archivos procesados o la carga termina, vuelve a dibujar la página. Sin scripts, el
 * avance se actualiza al recargar.
 */
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { apiNavegador } from "@/api/navegador";
import { INTERVALO_AVANCE_MS } from "@/components/progress-panel";

export function RefrescoCarga({ id, procesados }: { id: number; procesados: number }) {
  const router = useRouter();
  const { data } = useQuery({
    queryKey: ["carga", id],
    queryFn: async () => {
      const { data: carga, error } = await apiNavegador.GET("/api/v1/admin/cargas/{id}/", {
        params: { path: { id } },
      });
      if (!carga) throw error ?? new Error("Sin datos de la carga");
      return carga;
    },
    refetchInterval: (q) => (q.state.data?.estado === "TERMINADA" ? false : INTERVALO_AVANCE_MS),
  });

  useEffect(() => {
    if (!data) return;
    const ahora = data.avance?.procesados ?? data.archivos.length;
    if (data.estado !== "EN_CURSO" || ahora !== procesados) router.refresh();
  }, [data, procesados, router]);

  return null;
}
