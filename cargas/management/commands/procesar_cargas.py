"""[004] R-07, contracts/comandos.md: trabajador de las cargas confirmadas (T044).

Toma las cargas En curso por orden de confirmación y procesa sus archivos pendientes por orden,
cada uno en una transacción; reanuda lo que quedó a medias (un archivo interrumpido se vuelve a
procesar entero, R-08) y, en cada vuelta, elimina las revisiones vencidas. **Una sola
instancia**, aparte de ``procesar_extracciones`` (una carga no espera detrás de una extracción).

[004] Ampliación (P-05, R-24, T179): en cada vuelta también elimina los lotes de publicación
``PREPARADA`` vencidos y publica hasta 200 bloques del lote ``EN_CURSO`` más antiguo (uno por
transacción), alternando con los archivos de las cargas; reanuda el lote interrumpido desde su
primer bloque pendiente.

[004] HU-10 (RN-27, D-25): también descarta las eliminaciones ``PREPARADA`` vencidas y elimina
hasta 50 sorteos de la eliminación en lote ``EN_CURSO`` más antigua (uno por transacción).
"""

import time

from django.core.management.base import BaseCommand

from cargas import servicios
from resultados import servicios as servicios_resultados

ESPERA_ENTRE_REVISIONES = 2


class Command(BaseCommand):
    help = (
        "Procesa las cargas de archivos, las publicaciones y las eliminaciones en lote "
        "confirmadas (una instancia)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--una-vez", action="store_true", help="Procesa lo pendiente y termina."
        )

    def informar(self, archivo):
        self.stdout.write(
            f"Carga {archivo.carga_id}, archivo {archivo.orden}: {archivo.get_resultado_display()}"
        )

    def _vuelta_de_lotes(self) -> bool:
        """Hasta 200 bloques del lote más antiguo; ``True`` si había un lote (procesó bloques o lo
        dio por terminado), así ``--una-vez`` sigue con el siguiente."""
        habia, terminado = servicios_resultados.vuelta_de_lotes()
        if terminado:
            self.stdout.write(
                f"Publicación {terminado['id']}: {terminado['publicados']} publicados, "
                f"{terminado['fuera']} fuera"
            )
        return habia

    def _vuelta_de_eliminaciones(self) -> bool:
        """Hasta 50 sorteos de la eliminación en lote más antigua; ``True`` si había una."""
        habia, terminada = servicios_resultados.vuelta_de_eliminaciones()
        if terminada:
            self.stdout.write(
                f"Eliminación {terminada['id']}: {terminada['eliminados']} eliminados, "
                f"{terminada['fuera']} fuera"
            )
        return habia

    def handle(self, *args, una_vez=False, **opciones):
        while True:
            servicios.descartar_vencidas()
            servicios_resultados.descartar_lotes_vencidos()
            servicios_resultados.descartar_eliminaciones_vencidas()
            for carga in servicios.cargas_pendientes():
                servicios.procesar_carga(carga, informar=self.informar)
            if una_vez:
                while self._vuelta_de_lotes() | self._vuelta_de_eliminaciones():
                    for carga in servicios.cargas_pendientes():
                        servicios.procesar_carga(carga, informar=self.informar)
                return
            self._vuelta_de_lotes()
            self._vuelta_de_eliminaciones()
            time.sleep(ESPERA_ENTRE_REVISIONES)
