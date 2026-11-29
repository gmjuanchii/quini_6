"""Cuenta de usuario (data-model.md, FR-015, NFR-005, RN-37, RN-39) e historial de permisos
([004] data-model § 1.4, RN-19)."""

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    @staticmethod
    def normalizar(email: str) -> str:
        return (email or "").strip().lower()

    def create_user(self, email: str, password: str | None = None, **extra):
        email = self.normalizar(email)
        if not email:
            raise ValueError("El correo electrónico es obligatorio.")
        usuario = self.model(email=email, **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def get_by_natural_key(self, email: str):
        return self.get(email=self.normalizar(email))


class Usuario(AbstractBaseUser):
    email = models.EmailField("correo electrónico", unique=True)
    es_administrador = models.BooleanField(default=False)
    fecha_alta = models.DateTimeField(default=timezone.now)
    intentos_fallidos = models.SmallIntegerField(default=0)
    bloqueado_hasta = models.DateTimeField(null=True, blank=True)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self) -> str:
        return self.email


class CambioPermisoQuerySet(models.QuerySet):
    """[004] RN-19: el historial de permisos es de solo agregado."""

    def update(self, **kwargs):
        raise PermissionError("El historial de permisos es de solo agregado.")

    def delete(self):
        raise PermissionError("El historial de permisos es de solo agregado.")


class CambioPermiso(models.Model):
    """[004] RN-19, FR-024: cada otorgamiento y cada quita del permiso de administrador, con su
    autor (nulo = "consola") y la cuenta afectada. Del más reciente al más antiguo (AC-4.7)."""

    class Accion(models.TextChoices):
        OTORGAR = "OTORGAR", "Otorgó el permiso"
        QUITAR = "QUITAR", "Quitó el permiso"

    fecha_hora = models.DateTimeField(default=timezone.now)
    autor = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    cuenta = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="+")
    accion = models.CharField(max_length=8, choices=Accion.choices)

    objects = CambioPermisoQuerySet.as_manager()

    class Meta:
        ordering = ["-fecha_hora", "-id"]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionError("El historial de permisos es de solo agregado.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("El historial de permisos es de solo agregado.")
