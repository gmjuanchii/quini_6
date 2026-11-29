"""[004] Modelos de la carga de archivos (data-model § 1.1, § 1.2; research R-06, R-14).

Una ``Carga`` es la operación de un administrador sobre un lote; cada ``ArchivoCargado`` guarda el
archivo tal como se subió (también si no se pudo cargar), su revisión previa y su resultado. Una
carga En revisión vence a los 60 minutos y se elimina con sus archivos; una confirmada nunca se
elimina (``OrigenVersion`` protege sus archivos).
"""

from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

#: [004] FR-015, R-06: una revisión previa sin confirmar se descarta a los 60 minutos.
VIGENCIA_REVISION = timedelta(minutes=60)


class Carga(models.Model):
    class Estado(models.TextChoices):
        EN_REVISION = "EN_REVISION", "En revisión"
        EN_CURSO = "EN_CURSO", "En curso"
        TERMINADA = "TERMINADA", "Terminada"

    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.EN_REVISION)
    creada_en = models.DateTimeField(default=timezone.now)
    vence_en = models.DateTimeField()
    #: SHA-256 de la clave de sesión de quien subió los archivos; vacío desde que se confirma.
    sesion = models.CharField(max_length=64, blank=True, default="")
    confirmada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="+",
        null=True,
        blank=True,
    )
    confirmada_en = models.DateTimeField(null=True, blank=True)
    finalizada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-creada_en", "-id"]
        indexes = [models.Index(fields=["estado", "confirmada_en"], name="carga_cola")]
        constraints = [
            models.CheckConstraint(
                condition=(Q(estado="EN_REVISION") & Q(confirmada_en__isnull=True))
                | (~Q(estado="EN_REVISION") & Q(confirmada_en__isnull=False)),
                name="carga_confirmada_si_no_en_revision",
            ),
            models.CheckConstraint(
                condition=(Q(estado="TERMINADA") & Q(finalizada_en__isnull=False))
                | (~Q(estado="TERMINADA") & Q(finalizada_en__isnull=True)),
                name="carga_finalizada_si_terminada",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.vence_en is None:
            self.vence_en = self.creada_en + VIGENCIA_REVISION
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Carga {self.pk}"

    @property
    def confirmada(self) -> bool:
        return self.estado != Carga.Estado.EN_REVISION


#: [004] RN-15 (y R-08 / P-03): códigos de los motivos por los que un archivo no se carga.
MOTIVOS = (
    "NO_CSV",
    "TAMANO",
    "CODIFICACION",
    "FIN_DE_LINEA",
    "VACIO",
    "ENCABEZADO",
    "VERSION",
    "SIN_FILAS_VALIDAS",
    "SIN_PERMISO",
)


class ArchivoCargado(models.Model):
    class Resultado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        CARGADO = "CARGADO", "Cargado"
        CARGADO_CON_ADVERTENCIAS = "CARGADO_CON_ADVERTENCIAS", "Cargado con advertencias"
        NO_SE_PUDO_CARGAR = "NO_SE_PUDO_CARGAR", "No se pudo cargar"

    carga = models.ForeignKey(Carga, on_delete=models.CASCADE, related_name="archivos")
    orden = models.PositiveSmallIntegerField()
    nombre = models.CharField(max_length=255)
    tamano = models.PositiveIntegerField()
    #: [004] R-14, FR-015: byte a byte como se subió, también si no es UTF-8.
    contenido = models.BinaryField()
    version_contrato = models.CharField(max_length=3, blank=True, default="")
    filas = models.PositiveIntegerField(null=True, blank=True)
    sorteos = models.PositiveIntegerField(null=True, blank=True)
    #: ``RevisionArchivo`` (dominio/carga/tipos.py) calculada al subir.
    revision = models.JSONField(default=dict)
    resultado = models.CharField(
        max_length=24, choices=Resultado.choices, default=Resultado.PENDIENTE
    )
    motivo = models.CharField(max_length=40, blank=True, default="")
    #: ``ResultadoArchivo`` al terminar: lo que realmente ocurrió.
    detalle = models.JSONField(null=True, blank=True)
    procesado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["carga", "orden"]
        constraints = [
            models.UniqueConstraint(fields=["carga", "orden"], name="archivo_orden_unico"),
            models.CheckConstraint(
                condition=Q(orden__gte=1) & Q(orden__lte=20), name="archivo_orden_1_a_20"
            ),
            models.CheckConstraint(
                condition=(Q(resultado="PENDIENTE") & Q(procesado_en__isnull=True))
                | (~Q(resultado="PENDIENTE") & Q(procesado_en__isnull=False)),
                name="archivo_procesado_si_tiene_resultado",
            ),
            models.CheckConstraint(
                condition=(Q(resultado="NO_SE_PUDO_CARGAR") & ~Q(motivo=""))
                | (~Q(resultado="NO_SE_PUDO_CARGAR") & Q(motivo="")),
                name="archivo_motivo_si_no_se_pudo_cargar",
            ),
        ]

    def __str__(self) -> str:
        return self.nombre
