"""Quita el permiso de administrador a una cuenta existente ([001] contracts/comandos.md, RN-37;
[004] AC-4.8, RN-18: usa ``cuentas.servicios.quitar_permiso`` con autor "consola" y nunca deja la
aplicación sin administradores)."""

from django.core.management.base import BaseCommand, CommandError

from cuentas import servicios
from cuentas.models import Usuario, UsuarioManager
from dominio.mensajes import mensaje


class Command(BaseCommand):
    help = "Quita el permiso de administrador a la cuenta con el correo indicado."

    def add_arguments(self, parser):
        parser.add_argument("correo")

    def handle(self, *args, **opciones):
        correo = UsuarioManager.normalizar(opciones["correo"])
        cuenta = Usuario.objects.filter(email=correo).first()
        if cuenta is None:
            raise CommandError(mensaje("permisos.no_existe"), returncode=1)
        resultado = servicios.quitar_permiso(None, cuenta)
        if isinstance(resultado, servicios.ErrorPermiso):
            raise CommandError(mensaje(resultado.clave), returncode=1)
        self.stdout.write(mensaje("permisos.quitado", correo=resultado.email))
