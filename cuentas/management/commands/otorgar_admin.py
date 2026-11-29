"""Otorga el permiso de administrador a una cuenta existente ([001] contracts/comandos.md, RN-37;
[004] AC-4.8, RN-19: usa ``cuentas.servicios.otorgar_permiso`` con autor "consola")."""

from django.core.management.base import BaseCommand, CommandError

from cuentas import servicios
from dominio.mensajes import mensaje


class Command(BaseCommand):
    help = "Otorga el permiso de administrador a la cuenta con el correo indicado."

    def add_arguments(self, parser):
        parser.add_argument("correo")

    def handle(self, *args, **opciones):
        resultado = servicios.otorgar_permiso(None, opciones["correo"])
        if isinstance(resultado, servicios.ErrorPermiso):
            if resultado.codigo == "YA_ES_ADMIN":
                self.stdout.write(mensaje(resultado.clave))  # código 0, sin cambios
                return
            raise CommandError(mensaje(resultado.clave), returncode=1)
        self.stdout.write(mensaje("permisos.otorgado", correo=resultado.email))
