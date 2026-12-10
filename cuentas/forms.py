"""Formularios de cuentas: solo correo y contraseña (RN-39).

[003] HU-06, HU-11: textos del catálogo único; reglas previas (FR-033) que el servidor repite.
"""

from django import forms

from dominio.contrasena import LARGO_MINIMO, REQUISITOS, es_segura, evaluar
from dominio.mensajes import MENSAJES
from quini6.fechas import regla

CORREO_INVALIDO = MENSAJES["cuenta.correo_invalido"]
CONTRASENA_INSEGURA = MENSAJES["cuenta.contrasena_insegura"]
CONTRASENAS_DISTINTAS = MENSAJES["cuenta.contrasenas_distintas"]


def _correo() -> forms.EmailField:
    campo = forms.EmailField(
        label="Correo electrónico",
        max_length=254,
        error_messages={"required": MENSAJES["cuenta.falta_correo"], "invalid": CORREO_INVALIDO},
        widget=forms.EmailInput(attrs={"autocomplete": "email", "spellcheck": "false"}),
    )
    campo.reglas_previas = [regla("correo", "cuenta.correo_invalido")]  # AC-6.4
    return campo


def _contrasena(autocompletar: str, **extra) -> forms.CharField:
    return forms.CharField(
        label="Contraseña",
        strip=False,
        error_messages={"required": MENSAJES["cuenta.falta_contrasena"]},
        widget=forms.PasswordInput(attrs={"autocomplete": autocompletar}),  # AC-6.5
        **extra,
    )


class RegistroForm(forms.Form):
    """Rediseño de Crear cuenta (09/12/2026): la contraseña cumple ``dominio.contrasena`` (largo,
    mayúscula, minúscula, número y símbolo; [001] NFR-005 enmendado) y se escribe dos veces. La
    lista de requisitos (``ui/_requisitos_contrasena.html``) describe el campo."""

    email = _correo()
    password = _contrasena("new-password")
    password2 = forms.CharField(
        label=MENSAJES["rot.repetir_contrasena"],
        strip=False,
        error_messages={"required": MENSAJES["cuenta.falta_repetir_contrasena"]},
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        password = self.fields["password"]
        password.descrito_por = ["id_password_requisitos"]
        password.reglas_previas = [
            regla("contrasena_segura", "cuenta.contrasena_insegura", largo=LARGO_MINIMO)
        ]
        self.fields["password2"].reglas_previas = [
            regla("igual_a", "cuenta.contrasenas_distintas", campo="id_password")
        ]

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not es_segura(password):
            raise forms.ValidationError(CONTRASENA_INSEGURA)
        return password

    def clean(self):
        datos = super().clean()
        password, repetida = datos.get("password"), datos.get("password2")
        if password and repetida is not None and repetida != password:
            self.add_error("password2", CONTRASENAS_DISTINTAS)
        return datos

    def requisitos(self) -> list[dict]:
        """La lista para la plantilla. Si la contraseña enviada no cumplía, cada requisito lleva
        su estado (``cumple``) para mostrar cuál faltó (en rojo, por el error del campo); si no, la
        lista queda sin marcar (el campo vuelve vacío y el navegador la marca al escribir)."""
        marcas = {}
        if self.is_bound and "password" in self.errors:
            marcas = evaluar(self.data.get("password", ""))
        return [
            {"nombre": nombre, "texto": MENSAJES[clave], "cumple": marcas.get(nombre, False)}
            for nombre, clave in REQUISITOS
        ]


class IngresoForm(forms.Form):
    """El formato del correo se valida igual que en el navegador; un correo bien escrito que no
    existe recibe el mismo mensaje que una contraseña incorrecta ([001] AC-3.5)."""

    email = _correo()
    password = _contrasena("current-password")


class OtorgarPermisoForm(forms.Form):
    """[004] AC-4.2, AC-4.3: correo de la cuenta a la que se otorga el permiso."""

    correo = forms.EmailField(
        label=MENSAJES["permisos.correo"],
        max_length=254,
        error_messages={"required": MENSAJES["cuenta.falta_correo"], "invalid": CORREO_INVALIDO},
        widget=forms.EmailInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["correo"].reglas_previas = [regla("correo", "cuenta.correo_invalido")]
