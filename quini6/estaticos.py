"""Estáticos en local (solo con DEBUG): cada script y hoja de estilos lleva su versión.

`runserver` sirve `ui.js` o `app.css` siempre con el mismo nombre y sin `Cache-Control`, y el
navegador decide solo cuánto reusarlos: tras un cambio, F5 seguía usando el script viejo. Con
`?v=<fecha de modificación>` la dirección cambia con el archivo. En producción no hace falta: los
nombres llevan hash (`CompressedManifestStaticFilesStorage`).

Las fuentes quedan sin versión: el `preload` de la página y el `@font-face` de `app.css` deben
pedir la misma dirección.
"""

import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage

VERSIONADOS = (".js", ".css")


class EstaticosConVersion(StaticFilesStorage):
    def url(self, name):
        url = super().url(name)
        if not name.endswith(VERSIONADOS):
            return url
        ruta = finders.find(name)
        if not ruta:
            return url
        return f"{url}?v={os.stat(ruta).st_mtime_ns}"
