"""Concursos, versiones de resultados y registro de cambios (data-model.md, R-06).

Las versiones de números y de premios son inmutables una vez publicadas: una corrección
crea una versión nueva y la anterior pasa a ``REEMPLAZADA`` (RN-23). ``RegistroCambio``
es de solo agregado (NFR-006).
"""

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from dominio.tipos import ORDEN_MODALIDADES, Modalidad

ModalidadChoices = models.TextChoices(
    "ModalidadChoices", {m.name: (m.value, m.nombre) for m in ORDEN_MODALIDADES}
)


class EstadoVersion(models.TextChoices):
    BORRADOR = "BORRADOR", "Borrador"
    OBSERVADO = "OBSERVADO", "Observado"
    PUBLICADA = "PUBLICADA", "Publicada"
    REEMPLAZADA = "REEMPLAZADA", "Reemplazada"


ESTADOS_EN_TRABAJO = (EstadoVersion.BORRADOR, EstadoVersion.OBSERVADO)


class Bloque(models.TextChoices):
    CONCURSO = "CONCURSO", "Sorteo"  # [003] D-04: "sorteo" en la interfaz; el valor no cambia
    NUMEROS = "NUMEROS", "Números"
    PREMIOS = "PREMIOS", "Premios"


class Accion(models.TextChoices):
    CREAR_CONCURSO = "CREAR_CONCURSO", "Crear sorteo"
    MODIFICAR_CONCURSO = "MODIFICAR_CONCURSO", "Modificar sorteo"
    GUARDAR_BORRADOR = "GUARDAR_BORRADOR", "Guardar borrador"
    OBSERVAR = "OBSERVAR", "Observar"
    RESOLVER_OBSERVACION = "RESOLVER_OBSERVACION", "Resolver observación"
    PUBLICAR = "PUBLICAR", "Publicar"
    MARCAR_REVISION = "MARCAR_REVISION", "Marcar en revisión"
    QUITAR_REVISION = "QUITAR_REVISION", "Quitar revisión"
    INICIAR_CORRECCION = "INICIAR_CORRECCION", "Iniciar corrección"
    PUBLICAR_CORRECCION = "PUBLICAR_CORRECCION", "Publicar corrección"
    CARGAR_DESDE_ARCHIVO = "CARGAR_DESDE_ARCHIVO", "Cargar desde archivo"  # [004] AC-5.1


class Concurso(models.Model):
    numero = models.PositiveIntegerField(unique=True, db_index=True)
    fecha_sorteo = models.DateField(db_index=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    creado_en = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-fecha_sorteo", "-numero"]

    def __str__(self) -> str:
        return f"Sorteo N.º {self.numero}"


class ModalidadConcurso(models.Model):
    concurso = models.ForeignKey(Concurso, on_delete=models.CASCADE, related_name="modalidades")
    modalidad = models.CharField(max_length=20, choices=ModalidadChoices.choices)
    numeros_en_revision = models.BooleanField(default=False)
    numeros_motivo_revision = models.TextField(blank=True, default="")
    premios_en_revision = models.BooleanField(default=False)
    premios_motivo_revision = models.TextField(blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["concurso", "modalidad"], name="modalidad_unica_por_concurso"
            ),
            models.CheckConstraint(
                condition=Q(numeros_en_revision=False) | ~Q(numeros_motivo_revision=""),
                name="revision_numeros_con_motivo",
            ),
            models.CheckConstraint(
                condition=Q(premios_en_revision=False) | ~Q(premios_motivo_revision=""),
                name="revision_premios_con_motivo",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.concurso} — {self.modalidad_enum.nombre}"

    @property
    def modalidad_enum(self) -> Modalidad:
        return Modalidad(self.modalidad)

    def clean(self) -> None:
        if (
            self.numeros_en_revision
            and not self.versiones_numeros.filter(estado=EstadoVersion.PUBLICADA).exists()
        ):
            raise ValidationError("Solo se puede marcar en revisión un bloque publicado.")
        if (
            self.premios_en_revision
            and not self.versiones_premios.filter(estado=EstadoVersion.PUBLICADA).exists()
        ):
            raise ValidationError("Solo se puede marcar en revisión un bloque publicado.")


class VersionBase(models.Model):
    """Metadatos comunes de las versiones de números y de premios."""

    fuente_descripcion = models.CharField(max_length=300, blank=True, default="")
    fuente_fecha_consulta = models.DateField(null=True, blank=True)
    estado = models.CharField(
        max_length=12, choices=EstadoVersion.choices, default=EstadoVersion.BORRADOR
    )
    motivo_observacion = models.TextField(blank=True, default="")
    es_correccion = models.BooleanField(default=False)
    motivo_correccion = models.TextField(blank=True, default="")
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    creada_en = models.DateTimeField(default=timezone.now)
    actualizada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True
    )
    actualizada_en = models.DateTimeField(default=timezone.now)
    publicada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="+",
        null=True,
        blank=True,
    )
    publicada_en = models.DateTimeField(null=True, blank=True)
    reemplazada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    @property
    def fuente_completa(self) -> bool:
        return bool(self.fuente_descripcion.strip()) and self.fuente_fecha_consulta is not None

    @property
    def en_trabajo(self) -> bool:
        return self.estado in ESTADOS_EN_TRABAJO


def _restricciones_version(prefijo: str) -> list:
    return [
        models.UniqueConstraint(
            fields=["modalidad_concurso"],
            condition=Q(estado=EstadoVersion.PUBLICADA),
            name=f"{prefijo}_una_publicada",
        ),
        models.UniqueConstraint(
            fields=["modalidad_concurso"],
            condition=Q(estado__in=[EstadoVersion.BORRADOR, EstadoVersion.OBSERVADO]),
            name=f"{prefijo}_una_en_trabajo",
        ),
        models.CheckConstraint(
            condition=~Q(estado=EstadoVersion.OBSERVADO) | ~Q(motivo_observacion=""),
            name=f"{prefijo}_observado_con_motivo",
        ),
        models.CheckConstraint(
            condition=Q(es_correccion=False) | ~Q(motivo_correccion=""),
            name=f"{prefijo}_correccion_con_motivo",
        ),
    ]


class VersionNumeros(VersionBase):
    modalidad_concurso = models.ForeignKey(
        ModalidadConcurso, on_delete=models.PROTECT, related_name="versiones_numeros"
    )
    n1 = models.SmallIntegerField()
    n2 = models.SmallIntegerField()
    n3 = models.SmallIntegerField()
    n4 = models.SmallIntegerField()
    n5 = models.SmallIntegerField()
    n6 = models.SmallIntegerField()

    class Meta:
        constraints = [
            *_restricciones_version("vnumeros"),
            models.CheckConstraint(
                condition=Q(n1__gte=0)
                & Q(n2__gt=F("n1"))
                & Q(n3__gt=F("n2"))
                & Q(n4__gt=F("n3"))
                & Q(n5__gt=F("n4"))
                & Q(n6__gt=F("n5"))
                & Q(n6__lte=45),
                name="vnumeros_rango_y_orden",
            ),
        ]

    @property
    def numeros(self) -> frozenset[int]:
        return frozenset((self.n1, self.n2, self.n3, self.n4, self.n5, self.n6))

    def asignar_numeros(self, numeros) -> None:
        self.n1, self.n2, self.n3, self.n4, self.n5, self.n6 = sorted(numeros)

    def clean(self) -> None:
        if self.modalidad_concurso.modalidad == Modalidad.PREMIO_EXTRA.value:
            raise ValidationError("POZO EXTRA no tiene números propios (RN-15).")

    def valor_json(self) -> dict:
        return {"numeros": sorted(self.numeros)}


class VersionPremios(VersionBase):
    modalidad_concurso = models.ForeignKey(
        ModalidadConcurso, on_delete=models.PROTECT, related_name="versiones_premios"
    )
    aciertos_categoria_ganadora = models.SmallIntegerField(null=True, blank=True)
    sin_ganadores = models.BooleanField(default=False)

    class Meta:
        constraints = [
            *_restricciones_version("vpremios"),
            models.CheckConstraint(
                condition=Q(sin_ganadores=False) | Q(aciertos_categoria_ganadora__isnull=True),
                name="vpremios_sin_ganadores_excluye_categoria",
            ),
        ]

    def valor_json(self) -> dict:
        from dominio.importes import a_texto_decimal

        return {
            "aciertos_categoria_ganadora": self.aciertos_categoria_ganadora,
            "sin_ganadores": self.sin_ganadores,
            "categorias": [
                {
                    "categoria": c.categoria,
                    "ganadores": c.ganadores,
                    "importe_categoria": a_texto_decimal(c.importe_categoria),
                    "importe_individual": a_texto_decimal(c.importe_individual),
                    "pozo_vacante_acumulado": a_texto_decimal(c.pozo_vacante_acumulado),
                }
                for c in self.categorias.all()
            ],
        }


def _no_negativo(campo: str) -> Q:
    return Q(**{f"{campo}__isnull": True}) | Q(**{f"{campo}__gte": 0})


class PremioCategoria(models.Model):
    version_premios = models.ForeignKey(
        VersionPremios, on_delete=models.CASCADE, related_name="categorias"
    )
    categoria = models.CharField(max_length=10)
    ganadores = models.PositiveIntegerField(null=True, blank=True)
    importe_categoria = models.DecimalField(max_digits=16, decimal_places=2, null=True, blank=True)
    importe_individual = models.DecimalField(max_digits=16, decimal_places=2, null=True, blank=True)
    pozo_vacante_acumulado = models.DecimalField(
        max_digits=16, decimal_places=2, null=True, blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["version_premios", "categoria"], name="categoria_unica_por_version"
            ),
            models.CheckConstraint(
                condition=_no_negativo("importe_categoria")
                & _no_negativo("importe_individual")
                & _no_negativo("pozo_vacante_acumulado"),
                name="premio_importes_no_negativos",
            ),
        ]

    def clean(self) -> None:
        modalidad = Modalidad(self.version_premios.modalidad_concurso.modalidad)
        if self.categoria not in modalidad.categorias:
            raise ValidationError("La categoría no pertenece a la modalidad.")


class RegistroCambioQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise PermissionError("El registro de cambios es de solo agregado.")

    def delete(self):
        raise PermissionError("El registro de cambios es de solo agregado.")

    def eliminar_de_concurso(self, concurso) -> int:
        """[004] RN-24, RN-25, R-25: **única** vía de borrado del registro de cambios, para
        eliminar un sorteo completo sin dejar registro. Solo la llama
        ``resultados.servicios.eliminar_concurso`` (prueba estructural de
        ``tests/unit/carga/test_estructura_004.py``); ``update`` y ``delete`` siguen prohibidos."""
        cantidad, _ = models.QuerySet.delete(self.filter(concurso=concurso))
        return cantidad


class RegistroCambio(models.Model):
    concurso = models.ForeignKey(Concurso, on_delete=models.PROTECT, related_name="cambios")
    modalidad = models.CharField(
        max_length=20, choices=ModalidadChoices.choices, null=True, blank=True
    )
    bloque = models.CharField(max_length=10, choices=Bloque.choices)
    accion = models.CharField(max_length=24, choices=Accion.choices)
    valor_anterior = models.JSONField(null=True, blank=True)
    valor_nuevo = models.JSONField(null=True, blank=True)
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    fecha_hora = models.DateTimeField(default=timezone.now)
    motivo = models.TextField(blank=True, default="")
    fuente = models.TextField(blank=True, default="")
    #: [004] R-09: ``{carga, archivo, version_contrato}`` de la carga o de la publicación de una
    #: versión cargada desde un archivo; nulo para todo lo demás. Nunca se filtra por su contenido.
    origen = models.JSONField(null=True, blank=True)

    objects = RegistroCambioQuerySet.as_manager()

    class Meta:
        ordering = ["-fecha_hora", "-id"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise PermissionError("El registro de cambios es de solo agregado.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("El registro de cambios es de solo agregado.")


class OrigenVersion(models.Model):
    """[004] RN-10, FR-018, FR-025, R-10: archivo y metadatos de una versión cargada desde un CSV.

    Uno a uno con ``VersionNumeros`` o con ``VersionPremios`` (exactamente uno). ``datos`` guarda,
    por clave de dato (``numeros``, ``aciertos_categoria_ganadora``, ``sin_ganadores``,
    ``{CATEGORIA}.{campo}``), ``{valor_archivo, procedencia[], discrepancia, observaciones[],
    sin_corroborar, calculo, conservado}``. Solo lo leen las pantallas de administración: ninguna
    consulta pública lo nombra (tests/unit/carga/test_estructura_004.py).
    """

    version_numeros = models.OneToOneField(
        VersionNumeros,
        on_delete=models.PROTECT,
        related_name="origen",
        null=True,
        blank=True,
    )
    version_premios = models.OneToOneField(
        VersionPremios,
        on_delete=models.PROTECT,
        related_name="origen",
        null=True,
        blank=True,
    )
    archivo = models.ForeignKey(
        "cargas.ArchivoCargado", on_delete=models.PROTECT, related_name="origenes"
    )
    cargado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    cargado_en = models.DateTimeField(default=timezone.now)
    sorteo = models.JSONField(default=dict)
    datos = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(Q(version_numeros__isnull=False) & Q(version_premios__isnull=True))
                | (Q(version_numeros__isnull=True) & Q(version_premios__isnull=False)),
                name="origen_de_una_sola_version",
            )
        ]

    @property
    def version(self):
        return self.version_numeros or self.version_premios


#: [004] R-24: un lote preparado y sin confirmar vence a los 60 minutos (como la revisión de carga).
VIGENCIA_LOTE = timedelta(minutes=60)


class PublicacionLote(models.Model):
    """[004] HU-08, RN-23, R-24, data-model § 6.1: publicación de los sorteos filtrados.

    Preparar → confirmar → el trabajador ``procesar_cargas`` publica bloque por bloque (P-05).
    Solo lo leen las pantallas de administración (ninguna consulta pública lo nombra).
    """

    class Estado(models.TextChoices):
        PREPARADA = "PREPARADA", "Por confirmar"
        EN_CURSO = "EN_CURSO", "En curso"
        TERMINADA = "TERMINADA", "Terminada"

    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PREPARADA)
    creada_en = models.DateTimeField(default=timezone.now)
    vence_en = models.DateTimeField()
    #: SHA-256 de la clave de sesión que lo preparó; vacío desde que se confirma.
    sesion = models.CharField(max_length=64, blank=True, default="")
    #: Filtros normalizados (``FiltrosSorteos.a_parametros()``); ``{}`` = sin filtros (RN-23 g).
    filtros = models.JSONField(default=dict, blank=True)
    cotejo_confirmado = models.BooleanField(default=False)
    advertencias_confirmadas = models.BooleanField(default=False)
    #: AC-8.10 (hallazgo U1): quien inició el lote ya vio el aviso de lote terminado.
    aviso_mostrado = models.BooleanField(default=False)
    confirmada_en = models.DateTimeField(null=True, blank=True)
    finalizada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-creada_en", "-id"]
        indexes = [models.Index(fields=["estado", "confirmada_en"], name="lote_cola")]
        constraints = [
            models.CheckConstraint(
                condition=(Q(estado="PREPARADA") & Q(confirmada_en__isnull=True))
                | (~Q(estado="PREPARADA") & Q(confirmada_en__isnull=False)),
                name="lote_confirmado_si_no_preparado",
            ),
            models.CheckConstraint(
                condition=(Q(estado="TERMINADA") & Q(finalizada_en__isnull=False))
                | (~Q(estado="TERMINADA") & Q(finalizada_en__isnull=True)),
                name="lote_finalizado_si_terminado",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.vence_en is None:
            self.vence_en = self.creada_en + VIGENCIA_LOTE
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Publicación {self.pk}"


class BloqueLote(models.Model):
    """[004] RN-23 a a f, data-model § 6.2: un bloque pendiente de un lote, con la instantánea
    de la versión que se vio al preparar (``estado_visto`` y ``actualizada_en_vista``)."""

    class Clase(models.TextChoices):
        PUBLICAR = "PUBLICAR", "Se publica"
        CON_ADVERTENCIAS = "CON_ADVERTENCIAS", "Con advertencias"
        FUERA = "FUERA", "Queda fuera"

    class Resultado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        PUBLICADO = "PUBLICADO", "Publicado"
        FUERA = "FUERA", "Quedó fuera"

    lote = models.ForeignKey(PublicacionLote, on_delete=models.CASCADE, related_name="bloques")
    concurso = models.ForeignKey(Concurso, on_delete=models.CASCADE, related_name="+")
    modalidad = models.CharField(max_length=20, choices=ModalidadChoices.choices)
    bloque = models.CharField(max_length=10, choices=Bloque.choices)
    version_numeros = models.ForeignKey(
        VersionNumeros, on_delete=models.CASCADE, related_name="+", null=True, blank=True
    )
    version_premios = models.ForeignKey(
        VersionPremios, on_delete=models.CASCADE, related_name="+", null=True, blank=True
    )
    estado_visto = models.CharField(max_length=12, choices=EstadoVersion.choices)
    actualizada_en_vista = models.DateTimeField()
    clase = models.CharField(max_length=16, choices=Clase.choices)
    #: Lista de ``{codigo, texto}``: bloqueantes o motivo de exclusión (clase ``FUERA``).
    motivos = models.JSONField(default=list, blank=True)
    #: Lista de ``{codigo, texto}``: advertencias a confirmar (clase ``CON_ADVERTENCIAS``).
    advertencias = models.JSONField(default=list, blank=True)
    es_correccion = models.BooleanField(default=False)
    resultado = models.CharField(
        max_length=10, choices=Resultado.choices, default=Resultado.PENDIENTE
    )
    motivo_resultado = models.TextField(blank=True, default="")
    procesado_en = models.DateTimeField(null=True, blank=True)
    #: Orden de procesamiento: el del listado (fecha del sorteo descendente y modalidad).
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "id"]
        indexes = [models.Index(fields=["lote", "resultado"], name="bloque_lote_resultado")]
        constraints = [
            models.CheckConstraint(
                condition=(Q(version_numeros__isnull=False) & Q(version_premios__isnull=True))
                | (Q(version_numeros__isnull=True) & Q(version_premios__isnull=False)),
                name="bloque_lote_una_version",
            ),
            models.CheckConstraint(
                condition=(Q(resultado="PENDIENTE") & Q(procesado_en__isnull=True))
                | (~Q(resultado="PENDIENTE") & Q(procesado_en__isnull=False)),
                name="bloque_lote_procesado_si_no_pendiente",
            ),
        ]

    @property
    def version(self):
        return self.version_numeros or self.version_premios


class EliminacionLote(models.Model):
    """[004] HU-10, RN-27, D-25: eliminación de los sorteos seleccionados o filtrados.

    Mismo patrón que la publicación en lote: preparar (instantánea por sorteo) → confirmar → el
    trabajador ``procesar_cargas`` elimina sorteo por sorteo con ``servicios.eliminar_concurso``.
    Solo alcanza a los sorteos que no piden escribir su número (RN-24): sin bloques publicados ni
    en revisión y sin jugadas. No guarda qué sorteos se eliminaron, solo cuántos (RN-25): la fila
    de cada uno se va con el sorteo (``on_delete=CASCADE``).
    """

    class Estado(models.TextChoices):
        PREPARADA = "PREPARADA", "Por confirmar"
        EN_CURSO = "EN_CURSO", "En curso"
        TERMINADA = "TERMINADA", "Terminada"

    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PREPARADA)
    creada_en = models.DateTimeField(default=timezone.now)
    vence_en = models.DateTimeField()
    #: SHA-256 de la clave de sesión que la preparó; vacío desde que se confirma.
    sesion = models.CharField(max_length=64, blank=True, default="")
    #: Filtros normalizados del listado de origen (para "Volver" y el resumen).
    filtros = models.JSONField(default=dict, blank=True)
    #: ``True`` si se eligieron sorteos con las casillas; ``False``, todos los filtrados.
    seleccion = models.BooleanField(default=False)
    #: Sorteos a eliminar al confirmar (denominador del avance).
    total = models.PositiveIntegerField(default=0)
    eliminados = models.PositiveIntegerField(default=0)
    confirmada_en = models.DateTimeField(null=True, blank=True)
    finalizada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-creada_en", "-id"]
        indexes = [models.Index(fields=["estado", "confirmada_en"], name="eliminacion_cola")]

    def save(self, *args, **kwargs):
        if self.vence_en is None:
            self.vence_en = self.creada_en + VIGENCIA_LOTE
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Eliminación {self.pk}"


class SorteoEliminacion(models.Model):
    """[004] RN-27 a y c: un sorteo de una eliminación en lote, con la firma de lo que se vio al
    preparar. Se elimina junto con el sorteo (RN-25: no queda cuáles se eliminaron)."""

    class Clase(models.TextChoices):
        ELIMINAR = "ELIMINAR", "Se elimina"
        FUERA = "FUERA", "Queda fuera"

    class Resultado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        FUERA = "FUERA", "Quedó fuera"

    lote = models.ForeignKey(EliminacionLote, on_delete=models.CASCADE, related_name="sorteos")
    concurso = models.ForeignKey(Concurso, on_delete=models.CASCADE, related_name="+")
    #: SHA-256 de las versiones (estado y última actualización) y las jugadas al preparar.
    firma = models.CharField(max_length=64)
    clase = models.CharField(max_length=10, choices=Clase.choices)
    motivo = models.TextField(blank=True, default="")
    resultado = models.CharField(
        max_length=10, choices=Resultado.choices, default=Resultado.PENDIENTE
    )
    motivo_resultado = models.TextField(blank=True, default="")
    procesado_en = models.DateTimeField(null=True, blank=True)
    #: Orden del listado (fecha del sorteo descendente).
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "id"]
        indexes = [models.Index(fields=["lote", "resultado"], name="sorteo_elim_resultado")]
