"""Datos deterministas para los recorridos de Playwright ([003] R-23, T032).

Solo funciona con ``QUINI6_DEBUG=1`` y ``QUINI6_E2E=1``: **vacía la base** y crea cuentas, sorteos
publicados, jugadas y extracciones históricas en los cinco estados de [003] RN-01. Nunca se usa en
producción.

Las extracciones pasan por el proceso real de [002] (identificación, consolidación, clasificación,
resumen y CSV) con un cliente local que responde con las páginas de los escenarios de
``tests/fuentes_prueba/escenarios/`` (archivos de datos, sin red). Los sorteos y jugadas se escriben
con el ORM, como las fábricas de las pruebas, para no depender de los recorridos de carga.
"""

from __future__ import annotations

import json
import random
import secrets
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from cuentas.models import Usuario
from dominio.extraccion.tipos import EstadoExtraccion
from dominio.tipos import ORDEN_MODALIDADES, Modalidad
from extracciones.cliente_http import RespuestaHttp
from extracciones.fuentes.fichas import obtener_fichas
from extracciones.models import Extraccion
from extracciones.servicios import procesar_extraccion
from jugadas.models import Jugada
from quini6.fechas import hoy_buenos_aires
from resultados.models import Concurso, EstadoVersion, ModalidadConcurso, VersionNumeros

ESCENARIOS = Path(settings.BASE_DIR) / "tests" / "fuentes_prueba" / "escenarios"
CREDENCIALES = Path(settings.BASE_DIR) / "e2e" / ".credenciales.json"
#: [004] contracts/comandos.md: archivos CSV de muestra para los guiones de la carga.
DATOS_CARGAS = Path(settings.BASE_DIR) / "e2e" / "datos" / "cargas"
#: [004] quickstart § 4.1: sorteo publicado a mano (números y premios).
SORTEO_PUBLICADO = 3426
#: [004] T132, [005] T011: sorteos de la ampliación (HU-06 a HU-09), del 3100 al 3210
#: (e2e/apoyo/datos.ts): 105 con todos sus bloques publicados ([005] HU-10: "Administrar sorteos"
#: supera los 50 por página) y, al final, los casos especiales. El caso "observado" de [004] lo
#: reemplaza el sorteo ``SORTEOS_005["observado"]`` ([005] AC-5.5), para que en todo el conjunto
#: haya exactamente 3 sorteos "Listo para publicar" y 2 "Con errores bloqueantes" ([005] HU-11).
CASOS_AMPLIACION = (
    "sin_fuente",  # Con errores bloqueantes
    "perdida",  # Requiere publicación individual
    "mismos_numeros",  # Con advertencias
    "sin_corroborar",  # Con advertencias
    "listo",  # Listo para publicar
    "borrador_sin_jugadas",  # Listo para publicar
)
PUBLICADOS_AMPLIACION = 105
SORTEOS_AMPLIACION = PUBLICADOS_AMPLIACION + len(CASOS_AMPLIACION)
PRIMER_SORTEO_AMPLIACION = 3100
#: [005] T011: casos de la spec 005, cada uno con el ID que lo usa (e2e/apoyo/datos.ts, DATOS_005).
SORTEOS_005 = {
    "parcial": 3230,  # AC-5.5: 9 bloques, 7 publicados y 2 sin cargar (Sin pendientes)
    "observado": 3231,  # AC-5.5, AC-1.4: 5 publicados, 3 sin cargar, 1 observado (Con errores)
    "correccion": 3232,  # AC-1.6: bloque publicado con corrección en preparación (Listo)
    "sin_modalidades": 3233,  # AC-6.9: sin modalidades aplicables (Sin pendientes)
}
#: [005] AC-1.4: período de Estadísticas (Siempre Sale) con exactamente 1 sorteo sin información:
#: incluye "parcial" (números publicados) y "observado" (sin números de Siempre Sale).
PERIODO_UN_HUECO = (date(2022, 6, 1), date(2022, 6, 10))
#: [005] AC-1.3, AC-1.4: sorteo con exactamente 1 jugada de usuarios, la de "usuaria", con
#: exactamente 1 acierto (y sin premio) en Primer Sorteo.
SORTEO_UNA_JUGADA = 3319
#: [006] T014: combinaciones y sorteos de la simulación (e2e/apoyo/datos.ts, DATOS_006, que dice
#: qué se espera de cada uno). Clave → (sorteo, combinación con la que se simula). Todos de 2025
#: (del 02/01 al 26/01, sin otros sorteos publicados de preparar_e2e) salvo el de 2015.
SORTEOS_006 = {
    "primer_premio_2015": (2240, (1, 5, 14, 22, 33, 40)),  # AC-2.1, AC-2.15
    "revancha_cinco": (3240, (2, 8, 13, 21, 30, 39)),  # AC-2.2
    "tres_mas_tres": (3241, (5, 12, 20, 29, 35, 41)),  # AC-2.3
    "dos_modalidades": (3242, (4, 10, 19, 26, 33, 38)),  # AC-2.4
    "importe_pendiente": (3243, (6, 14, 23, 31, 37, 43)),  # AC-2.5
    "borrador": (3244, (8, 16, 24, 32, 40, 44)),  # AC-2.6
    "en_revision": (3245, (7, 13, 22, 30, 38, 41)),  # AC-2.7
    "extra_incompleto": (3246, (1, 11, 21, 31, 41, 44)),  # AC-2.8
    "extra_repartido": (3247, (2, 12, 22, 32, 42, 43)),  # AC-2.9
    "revancha_con_extra": (3248, (3, 14, 25, 30, 35, 40)),  # AC-2.10
    "siempre_sale_cinco": (3249, (6, 13, 20, 29, 34, 39)),  # AC-2.11, ganadora de 5
    "siempre_sale_ganadora_seis": (3250, (6, 13, 20, 29, 34, 39)),  # AC-2.11, ganadora de 6
    "siempre_sale_sin_ganadora": (3251, (5, 10, 16, 23, 31, 38)),  # AC-2.12, RN-13
    "vacante": (3252, (8, 17, 26, 35, 41, 44)),  # AC-2.14, RN-12
}
#: [006] AC-5.1: 12 sorteos (3270 a 3281, febrero de 2025) con Tercer Premio en Primer Sorteo y en
#: La Segunda para COMBINACION_CON_PREMIOS: 24 premios en PERIODO_SERIE, sin pendientes.
COMBINACION_CON_PREMIOS = (3, 7, 11, 15, 28, 42)
#: [006] AC-1.5: sin premio en ningún sorteo publicado de preparar_e2e.
COMBINACION_SIN_PREMIOS = (0, 9, 18, 27, 36, 45)
PRIMER_SORTEO_SERIE = 3270
SORTEOS_SERIE = 12
PERIODO_SERIE = (date(2025, 2, 1), date(2025, 2, 28))
BASES = {"F1": "http://e2e.local/f1", "F2": "http://e2e.local/f2", "F3": "http://e2e.local/f3"}
CUENTAS = {
    "admin": ("admin@e2e.local", True),
    "admin2": ("admin2@e2e.local", True),
    "usuaria": ("usuaria@e2e.local", False),
    "sinjugadas": ("sinjugadas@e2e.local", False),
}
#: Escenario de [002] → etiqueta que produce ([003] RN-01).
#: Período del quickstart de [002] (sorteos 3422 a 3426); el último, entre dos sorteos.
EXTRACCIONES = [
    ("normal", date(2026, 11, 1), date(2026, 11, 15)),
    ("discrepancias", date(2026, 11, 1), date(2026, 11, 15)),
    ("estructura", date(2026, 11, 1), date(2026, 11, 15)),
    ("fallas", date(2026, 11, 1), date(2026, 11, 15)),
    ("normal", date(2026, 11, 2), date(2026, 11, 3)),  # entre dos sorteos: sin sorteos
]
TOTAL_EXTRACCIONES = 25
FUENTE = ("Extracto oficial de prueba (e2e)", date(2026, 1, 10))


class ClienteEscenario:
    """Responde como el servidor de fuentes de prueba de [002] con los archivos del escenario."""

    def __init__(self, nombre: str):
        self.carpeta = ESCENARIOS / nombre
        datos = json.loads((self.carpeta / "escenario.json").read_text(encoding="utf-8"))
        self.rutas: dict[str, dict] = datos["rutas"]
        self.momento = datetime(2026, 11, 19, 13, 15, tzinfo=UTC)

    def obtener(self, fuente, url: str) -> RespuestaHttp:
        regla = self.rutas.get(urlsplit(url).path.replace("http://e2e.local", ""))
        if regla is None:
            return RespuestaHttp(404, "", None, self.momento)
        if regla.get("demora"):
            return RespuestaHttp(None, None, "TimeoutError: timed out", self.momento)
        texto = ""
        if regla.get("pagina"):
            texto = (self.carpeta / regla["pagina"]).read_text(encoding="utf-8")
        return RespuestaHttp(int(regla.get("codigo", 200)), texto, None, self.momento)


class Command(BaseCommand):
    help = "Vacía la base y crea datos deterministas para Playwright (solo desarrollo y CI)."

    def add_arguments(self, parser):
        parser.add_argument("--vacio", action="store_true", help="Solo crea las cuentas (T097).")
        parser.add_argument(
            "--sorteos",
            dest="total_sorteos",
            type=int,
            default=0,
            help=(
                "[005] NFR-007: completa hasta N sorteos con sus bloques publicados (para medir "
                "la entrada de Administración); no cambia los listos ni los que tienen errores."
            ),
        )

    def handle(self, *args, vacio: bool = False, total_sorteos: int = 0, **opciones):
        if not (settings.DEBUG and getattr(settings, "QUINI6_E2E", False)):
            raise CommandError(
                "preparar_e2e solo funciona con QUINI6_DEBUG=1 y QUINI6_E2E=1: vacía la base."
            )
        call_command("flush", interactive=False, verbosity=0)
        azar = random.Random(3250)
        with transaction.atomic():
            cuentas = self._cuentas()
            if not vacio:
                sorteos = self._sorteos(cuentas["admin"][0], azar)
                self._jugadas(cuentas["usuaria"][0], sorteos, azar)
        if not vacio:
            self._extracciones(cuentas["admin"][0], cuentas["admin2"][0])
            self._publicado_a_mano(cuentas["admin"][0])
            self._sorteos_ampliacion()
            self._sorteos_005(cuentas["usuaria"][0])
            self._sorteos_006(cuentas["usuaria"][0])
            if total_sorteos:
                self._completar_sorteos(total_sorteos)
        self._archivos_de_carga()
        CREDENCIALES.parent.mkdir(parents=True, exist_ok=True)
        CREDENCIALES.write_text(
            json.dumps(
                {clave: {"correo": u.email, "contrasena": c} for clave, (u, c) in cuentas.items()},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        for clave, (usuario, contrasena) in cuentas.items():
            self.stdout.write(f"{clave}: {usuario.email} / {contrasena}")
        ruta = CREDENCIALES
        if ruta.is_relative_to(settings.BASE_DIR):
            ruta = ruta.relative_to(settings.BASE_DIR)
        self.stdout.write(f"Credenciales en {ruta}")

    def _cuentas(self) -> dict[str, tuple[Usuario, str]]:
        cuentas = {}
        for clave, (correo, admin) in CUENTAS.items():
            contrasena = secrets.token_urlsafe(12)
            usuario = Usuario.objects.create_user(
                email=correo, password=contrasena, es_administrador=admin
            )
            cuentas[clave] = (usuario, contrasena)
        return cuentas

    def _sorteos(self, autor: Usuario, azar: random.Random) -> list[Concurso]:
        """20 sorteos publicados (miércoles y domingos) de 2025 y 2026, con sus números."""
        sorteos = []
        fecha = date(2025, 3, 2)
        for indice in range(20):
            concurso = Concurso.objects.create(
                numero=3300 + indice, fecha_sorteo=fecha, creado_por=autor
            )
            for modalidad in ORDEN_MODALIDADES:
                mc = ModalidadConcurso.objects.create(concurso=concurso, modalidad=modalidad.value)
                if modalidad is Modalidad.PREMIO_EXTRA:
                    continue
                self._publicar_numeros(mc, autor, sorted(azar.sample(range(46), 6)), fecha)
            sorteos.append(concurso)
            fecha += timedelta(days=3 if fecha.weekday() == 6 else 4)
            if indice == 9:
                fecha = date(2026, 3, 1)
        # [003] HU-10, Fase 16: un sorteo próximo, sin números publicados, que admite jugadas
        # ([001] RN-07), fuera de la lista devuelta (las jugadas de ejemplo usan los publicados).
        proximo = Concurso.objects.create(
            numero=3320, fecha_sorteo=hoy_buenos_aires() + timedelta(days=7), creado_por=autor
        )
        for modalidad in ORDEN_MODALIDADES:
            ModalidadConcurso.objects.create(concurso=proximo, modalidad=modalidad.value)
        return sorteos

    def _publicar_numeros(self, mc, autor, numeros, fecha: date) -> None:
        momento = timezone.make_aware(datetime(fecha.year, fecha.month, fecha.day, 23, 0))
        version = VersionNumeros(
            modalidad_concurso=mc,
            estado=EstadoVersion.PUBLICADA,
            fuente_descripcion=FUENTE[0],
            fuente_fecha_consulta=FUENTE[1],
            creada_por=autor,
            actualizada_por=autor,
            publicada_por=autor,
            publicada_en=momento,
        )
        version.asignar_numeros(numeros)
        version.save()

    def _jugadas(self, usuaria: Usuario, sorteos: list[Concurso], azar: random.Random) -> None:
        for concurso in sorteos[-3:]:
            jugada = Jugada(usuario=usuaria, concurso=concurso, costo=Decimal("1500.00"))
            if concurso.numero == SORTEO_UNA_JUGADA:
                jugada.asignar_numeros(self._un_acierto(concurso))
            else:
                jugada.asignar_numeros(azar.sample(range(46), 6))
            jugada.save()

    def _un_acierto(self, concurso: Concurso) -> list[int]:
        """[005] AC-1.4: un número de Primer Sorteo y cinco que no salieron en esa modalidad."""
        sorteados = sorted(
            VersionNumeros.objects.get(
                modalidad_concurso__concurso=concurso,
                modalidad_concurso__modalidad=ORDEN_MODALIDADES[0].value,
                estado=EstadoVersion.PUBLICADA,
            ).numeros
        )
        otros = [n for n in range(46) if n not in sorteados]
        return [sorteados[0], *otros[:5]]

    def _extracciones(self, admin: Usuario, admin2: Usuario) -> None:
        fichas = obtener_fichas(BASES)
        base = timezone.make_aware(datetime(2026, 11, 1, 9, 0))
        for indice in range(TOTAL_EXTRACCIONES):
            escenario, desde, hasta = EXTRACCIONES[indice % len(EXTRACCIONES)]
            extraccion = Extraccion.objects.create(
                creada_por=admin,
                desde=desde,
                hasta=hasta,
                estado=EstadoExtraccion.EN_CURSO.value,
                iniciada_en=base + timedelta(hours=indice * 7),
            )
            procesar_extraccion(extraccion, ClienteEscenario(escenario), fichas)
        # Una extracción en curso de otra cuenta administradora (RN-03, AC-3.5): queda en espera.
        Extraccion.objects.create(
            creada_por=admin2,
            # Período cubierto por los escenarios (el trabajador lo resuelve en segundos si corre).
            desde=date(2026, 11, 4),
            hasta=date(2026, 11, 11),
            estado=EstadoExtraccion.EN_CURSO.value,
            iniciada_en=base + timedelta(days=10),
        )

    def _publicado_a_mano(self, autor: Usuario) -> None:
        """[004] quickstart § 4.1: el 3426 publicado a mano (con el ORM, como ``_publicar_numeros``)
        con los valores de ``tests.cargas_muestras.sorteo_recuperado(3426)`` salvo el pozo de
        Revancha, así un archivo con ese sorteo trae "otro importe"."""
        from dominio.carga.planificacion import planificar
        from dominio.carga.revision import leer_e_interpretar
        from resultados.models import PremioCategoria, VersionPremios
        from tests import cargas_muestras as muestras

        texto = muestras.csv_3_0(muestras.sorteo_recuperado(SORTEO_PUBLICADO))
        manual = texto.replace("1450000000.00", "1400000000.00").encode("utf-8")
        _, (sorteo,) = leer_e_interpretar("manual.csv", manual)
        plan = planificar(sorteo, None, "manual.csv")
        concurso = Concurso.objects.create(
            numero=SORTEO_PUBLICADO, fecha_sorteo=plan.fecha, creado_por=autor
        )
        momento = timezone.make_aware(datetime(2026, 10, 20, 9, 0))
        comunes = {
            "estado": EstadoVersion.PUBLICADA,
            "fuente_descripcion": FUENTE[0],
            "fuente_fecha_consulta": FUENTE[1],
            "creada_por": autor,
            "actualizada_por": autor,
            "publicada_por": autor,
            "publicada_en": momento,
        }
        for modalidad in plan.modalidades_a_crear:
            ModalidadConcurso.objects.create(concurso=concurso, modalidad=modalidad.value)
        for bloque in plan.bloques:
            mc = concurso.modalidades.get(modalidad=bloque.modalidad.value)
            if bloque.bloque == "numeros":
                version = VersionNumeros(modalidad_concurso=mc, **comunes)
                version.asignar_numeros(bloque.valores["numeros"])
                version.save()
                continue
            version = VersionPremios.objects.create(
                modalidad_concurso=mc,
                aciertos_categoria_ganadora=bloque.valores["aciertos_categoria_ganadora"],
                sin_ganadores=bloque.valores["sin_ganadores"],
                **comunes,
            )
            for codigo in bloque.modalidad.categorias:
                PremioCategoria.objects.create(
                    version_premios=version,
                    categoria=codigo,
                    **{
                        campo: bloque.valores[f"{codigo}.{campo}"]
                        for campo in (
                            "ganadores",
                            "importe_categoria",
                            "importe_individual",
                            "pozo_vacante_acumulado",
                        )
                    },
                )

    def _sorteos_ampliacion(self) -> None:
        """[004] T132, contracts/comandos.md § Ampliación: sorteos de 2023 y 2024 para los guiones
        ``004-hu06`` a ``004-hu09`` (quickstart § 7). [005] T011: los 105 comunes quedan con todos
        sus bloques publicados (HU-10, SC-003) y solo los casos especiales tienen pendientes."""
        from tests.fabricas import crear_escenario_listado

        crear_escenario_listado(
            cantidad=SORTEOS_AMPLIACION,
            anios=(2023, 2024),
            con_pendientes=0,
            primer_numero=PRIMER_SORTEO_AMPLIACION,
            especiales=CASOS_AMPLIACION,
        )

    def _sorteos_005(self, usuaria: Usuario) -> None:
        """[005] T011: los casos de ``SORTEOS_005`` y una jugada editable (auditoría § 10)."""
        from tests.fabricas import cargar_numeros, cargar_premios, crear_concurso

        ps, ls, rv, ss, _pe = ORDEN_MODALIDADES
        # AC-5.5: 7 de 9 bloques publicados · 2 sin cargar (premios de Siempre Sale y Premio Extra).
        parcial = crear_concurso(SORTEOS_005["parcial"], date(2022, 6, 5))
        for indice, modalidad in enumerate((ps, ls, rv, ss)):
            cargar_numeros(parcial, modalidad, range(indice + 1, indice + 7))
        for modalidad in (ps, ls, rv):
            cargar_premios(parcial, modalidad)
        # AC-5.5: 5 de 9 publicados · 3 sin cargar · 1 observado (premios de Revancha).
        observado = crear_concurso(SORTEOS_005["observado"], date(2022, 6, 8))
        for indice, modalidad in enumerate((ps, ls, rv)):
            cargar_numeros(observado, modalidad, range(indice + 10, indice + 16))
        for modalidad in (ps, ls):
            cargar_premios(observado, modalidad)
        cargar_premios(observado, rv, estado=EstadoVersion.OBSERVADO)
        # AC-1.6: números de Primer Sorteo publicados con una corrección en preparación.
        correccion = crear_concurso(SORTEOS_005["correccion"], date(2022, 6, 12), modalidades=(ps,))
        cargar_numeros(correccion, ps, range(20, 26))
        cargar_numeros(
            correccion, ps, range(21, 27), estado=EstadoVersion.BORRADOR, es_correccion=True
        )
        # AC-6.9: un sorteo sin modalidades aplicables.
        crear_concurso(SORTEOS_005["sin_modalidades"], date(2022, 6, 15), modalidades=())
        # Auditoría § 10: una jugada en un sorteo sin resultados (el próximo), editable.
        jugada = Jugada(
            usuario=usuaria, concurso=Concurso.objects.get(numero=3320), costo=Decimal("1500.00")
        )
        jugada.asignar_numeros([2, 9, 17, 23, 31, 40])
        jugada.save()

    def _sorteos_006(self, usuaria: Usuario) -> None:
        """[006] T014 (quickstart § 3.B): un sorteo por regla de premios de HU-02, cada uno con
        su combinación de ``SORTEOS_006``; la serie de AC-5.1 y la jugada de 2015 de AC-2.15.

        Ninguno queda "Listo para publicar" ni "Con errores bloqueantes" ([005] HU-11): el
        Borrador de AC-2.6 repite los números en dos modalidades ("Con advertencias")."""
        from tests.fabricas import cargar_numeros, cargar_premios, crear_concurso
        from tests.fabricas import marcar_en_revision as en_revision

        ps, ls, rv, ss, pe = ORDEN_MODALIDADES
        importes = {
            "PRIMER": "250000000.00",
            "SEGUNDO": "1250000.00",
            "TERCER": "9500.00",
            "UNICO": "80000000.00",
            "GANADORA": "4500000.00",
        }

        def caso(clave: str, modalidades) -> tuple[Concurso, tuple[int, ...]]:
            numero, combinacion = SORTEOS_006[clave]
            fecha = date(2025, 1, 2) + timedelta(days=2 * (numero - 3240))
            if numero < 3000:
                fecha = date(2015, 6, 7)
            return crear_concurso(numero, fecha, modalidades), combinacion

        def publicar(concurso, modalidad, numeros=None, premios=True, ganadora=None, **cambios):
            """Números y premios publicados el día del sorteo; por defecto, 2 ganadores por
            categoría con su importe individual."""
            fecha = concurso.fecha_sorteo
            if numeros is not None:
                cargar_numeros(concurso, modalidad, numeros, publicada_en=fecha)
            if premios:
                pagados = {
                    c: {"ganadores": 2, "importe_individual": importes[c]}
                    for c in modalidad.categorias
                }
                pagados.update(cambios)
                cargar_premios(
                    concurso,
                    modalidad,
                    pagados,
                    aciertos_categoria_ganadora=ganadora,
                    publicada_en=fecha,
                )

        # AC-2.1: 6 aciertos en Primer Sorteo de 2015 (sin Premio Extra, AC-2.13).
        concurso, combinacion = caso("primer_premio_2015", (ps, ls, rv, ss))
        publicar(concurso, ps, combinacion)
        publicar(concurso, ls, (2, 6, 13, 24, 31, 44))
        publicar(concurso, rv, (4, 8, 16, 25, 35, 43))
        publicar(concurso, ss, (10, 17, 20, 29, 37, 41), ganadora=6)
        # AC-2.15: jugada registrada la víspera, antes de publicar los números.
        vispera = timezone.make_aware(datetime(2015, 6, 6, 20, 0))
        jugada = Jugada(
            usuario=usuaria,
            concurso=concurso,
            costo=Decimal("1500.00"),
            creada_en=vispera,
            modificada_en=vispera,
        )
        jugada.asignar_numeros(combinacion)
        jugada.save()

        # AC-2.2: 5 aciertos en Revancha.
        concurso, _ = caso("revancha_cinco", (ps, ls, rv))
        publicar(concurso, ps, (1, 6, 17, 25, 34, 41))
        publicar(concurso, ls, (4, 11, 19, 26, 37, 43))
        publicar(concurso, rv, (2, 8, 13, 21, 30, 44))
        # AC-2.3: 3 aciertos en Primer Sorteo y otros 3 en La Segunda.
        concurso, _ = caso("tres_mas_tres", (ps, ls))
        publicar(concurso, ps, (1, 5, 6, 12, 20, 44))
        publicar(concurso, ls, (2, 8, 16, 29, 35, 41))
        # AC-2.4: Tercer Premio (4) en Primer Sorteo y Segundo Premio (5) en La Segunda.
        concurso, _ = caso("dos_modalidades", (ps, ls))
        publicar(concurso, ps, (1, 4, 10, 19, 26, 44))
        publicar(concurso, ls, (2, 4, 10, 19, 26, 33))
        # AC-2.5: Primer Premio sin importe individual publicado y Tercer Premio sin premios.
        concurso, combinacion = caso("importe_pendiente", (ps, ls))
        publicar(concurso, ps, combinacion, PRIMER={"ganadores": 1, "importe_individual": None})
        publicar(concurso, ls, (1, 2, 6, 14, 23, 31), premios=False)
        # AC-2.6: la combinación sale entera en La Segunda y en Revancha, ambas en Borrador.
        concurso, combinacion = caso("borrador", (ps, ls, rv))
        publicar(concurso, ps, (1, 5, 13, 21, 29, 37))
        cargar_numeros(concurso, ls, combinacion, estado=EstadoVersion.BORRADOR)
        cargar_numeros(concurso, rv, combinacion, estado=EstadoVersion.BORRADOR)
        # AC-2.7: Primer Premio en una extracción "En revisión".
        concurso, combinacion = caso("en_revision", (ps,))
        publicar(concurso, ps, combinacion)
        en_revision(concurso, ps, "numeros", "Revisión de prueba")
        # AC-2.8: 3 + 3 en el conjunto del Premio Extra, con La Segunda sin cargar.
        concurso, _ = caso("extra_incompleto", (ps, ls, rv, pe))
        publicar(concurso, ps, (1, 5, 6, 8, 11, 21))
        publicar(concurso, rv, (10, 12, 14, 31, 41, 44))
        publicar(concurso, pe, ganadora=6)
        # AC-2.9: 2 + 2 + 2 en el conjunto del Premio Extra (ganadora de 6).
        concurso, _ = caso("extra_repartido", (ps, ls, rv, pe))
        publicar(concurso, ps, (1, 2, 5, 6, 8, 12))
        publicar(concurso, ls, (4, 10, 14, 16, 22, 32))
        publicar(concurso, rv, (17, 19, 20, 23, 42, 43))
        publicar(concurso, pe, ganadora=6)
        # AC-2.10: 6 aciertos en Revancha en un sorteo con Premio Extra (RN-53).
        concurso, combinacion = caso("revancha_con_extra", (ps, ls, rv, pe))
        publicar(concurso, ps, (1, 2, 5, 6, 8, 10))
        publicar(concurso, ls, (4, 12, 16, 19, 22, 24))
        publicar(concurso, rv, combinacion)
        publicar(concurso, pe, ganadora=6)
        # AC-2.11: 5 aciertos en Siempre Sale, con ganadora de 5 y, en el siguiente, de 6.
        for clave, ganadora in (("siempre_sale_cinco", 5), ("siempre_sale_ganadora_seis", 6)):
            concurso, _ = caso(clave, (ps, ss))
            publicar(concurso, ps, (2, 4, 8, 10, 12, 14))
            publicar(concurso, ss, (1, 6, 13, 20, 29, 34), ganadora=ganadora)
        # AC-2.12: 3 aciertos en Siempre Sale sin premios publicados (sin categoría ganadora).
        concurso, _ = caso("siempre_sale_sin_ganadora", (ps, ss))
        publicar(concurso, ps, (1, 8, 12, 14, 20, 22))
        publicar(concurso, ss, (2, 4, 5, 6, 10, 16), premios=False)
        # AC-2.14: 6 aciertos con el Primer Premio vacante.
        concurso, combinacion = caso("vacante", (ps,))
        publicar(concurso, ps, combinacion, PRIMER={"ganadores": 0, "importe_individual": "0.00"})

        # AC-5.1: Tercer Premio en Primer Sorteo y en La Segunda en cada sorteo de la serie.
        relleno = [
            n for n in range(46) if n not in COMBINACION_CON_PREMIOS + COMBINACION_SIN_PREMIOS
        ]
        for i in range(SORTEOS_SERIE):
            concurso = crear_concurso(
                PRIMER_SORTEO_SERIE + i, PERIODO_SERIE[0] + timedelta(days=2 * i), (ps, ls)
            )
            otros = (relleno[i], relleno[i + 12])
            tercer = {"ganadores": 300 + i, "importe_individual": f"{9000 + 250 * i}.00"}
            publicar(concurso, ps, (3, 7, 11, 15, *otros), TERCER=tercer)
            publicar(concurso, ls, (11, 15, 28, 42, *otros), TERCER=tercer)

    def _completar_sorteos(self, total: int) -> None:
        """[005] NFR-007, quickstart 11.6: completa hasta ``total`` sorteos con todos sus bloques
        publicados (de 2010 a 2021, desde el N.º 10000), sin pendientes nuevos."""
        from tests.fabricas import crear_escenario_listado

        faltan = total - Concurso.objects.count()
        if faltan > 0:
            crear_escenario_listado(
                cantidad=faltan,
                anios=(2010, 2021),
                con_pendientes=0,
                primer_numero=10000,
                especiales=False,
            )

    def _archivos_de_carga(self) -> None:
        """[004] T060: los archivos de quickstart § 1 en ``e2e/datos/cargas/``."""
        from tests import cargas_muestras

        cargas_muestras.escribir_todos(DATOS_CARGAS)
        # HU-02 y HU-05: el 3426 con "otro importe" que el publicado a mano (pozo de Revancha) y
        # una segunda versión con otro valor más, para dos cargas sucesivas.
        texto = cargas_muestras.csv_3_0(cargas_muestras.sorteo_recuperado(SORTEO_PUBLICADO))
        (DATOS_CARGAS / "sorteo-3426.csv").write_bytes(texto.encode("utf-8"))
        segundo = texto.replace("1450000000.00", "1500000000.00")
        (DATOS_CARGAS / "sorteo-3426-b.csv").write_bytes(segundo.encode("utf-8"))
