# 📥 Descargas caducadas: plugin para Fenn

Tu carpeta Descargas por antigüedad (frescos, olvidados, caducados) con limpieza a la papelera y orden por tipo.

*[Read in English](README.md)*

La interfaz está en español e inglés: sigue el idioma de Windows y se cambia con los botones
**English / Español** al pie de la página del plugin.

Plugin para la notch de [Fenn](https://fenn.click) (Windows). Id del plugin: `vd-descargas`.

## Qué hace

Agrupa todo lo que hay en Descargas según cuándo lo bajaste o lo abriste por última vez:

- 🟢 **Frescos**: menos de 7 días.
- 🟡 **Olvidados**: de 7 días hasta el límite.
- 🔴 **Caducados**: más de 30 días (configurable: 14, 30, 60 o 90).

Cada grupo muestra cuántos elementos tiene y **cuánto pesa** (las carpetas también cuentan).

- **Clic** en un archivo fresco u olvidado lo abre.
- **Doble clic** en un caducado lo manda a la **papelera**.
- **«Caducados a la papelera»**: limpia todos de una vez (con confirmación).
- **«Ordenar por tipo»**: mueve los archivos sueltos a `Imágenes`, `Vídeos`, `Música`, `Documentos`,
  `Comprimidos`, `Instaladores`, `Código` y `Otros`. Se salta lo que aún se está descargando, y con **↺** lo
  devuelves todo a su sitio.
- El tile avisa de cuántos GB caducados tienes.

## Detalles

- Nunca borra nada definitivamente: todo va a la **papelera de reciclaje**.
- Detecta la carpeta Descargas real aunque la hayas movido a otro disco.

## Requisitos

- Windows 10 u 11 con [Fenn](https://fenn.click) 0.6 o posterior.
- [Python 3.8+](https://www.python.org/downloads/windows/) disponible como `python` en el PATH.
- Nada más: solo usa la biblioteca estándar de Python.

## Instalación

**Desde Fenn (recomendado)**

1. En Fenn, abre la sección de **Plugins** y elige instalar desde un enlace de GitHub.
2. Pega la dirección de este repositorio: `https://github.com/adrielmajo/fenn-descargas-caducadas`.
3. Acepta el aviso: los plugins se ejecutan con tus permisos, como cualquier programa.

**A mano**

1. Descarga el ZIP de la última versión (**Releases**) o pulsa **Code → Download ZIP**.
2. Copia la carpeta en `%APPDATA%\Fenn\plugins\vd-descargas` (el nombre de la carpeta tiene que ser `vd-descargas`).
3. Fenn la detecta sola en unos segundos. Si no, reinícialo.

Para desinstalar, borra `%APPDATA%\Fenn\plugins\vd-descargas` y sus datos en `%APPDATA%\Fenn\plugin-data\vd-descargas`.

## Archivos

| Archivo | Para qué |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | Este documento |
| `README.md` | Este documento en inglés |
| `THIRD-PARTY-NOTICES.txt` | Licencia MIT del SDK `fenn.py` |
| `fenn.py` | SDK de plugins de Fenn para Python (MIT) |
| `i18n.py` | Textos de la interfaz en inglés y español |
| `main.py` | El plugin (lógica y vistas de la notch) |
| `plugin.toml` | Manifiesto que lee Fenn (nombre, icono, comando, tamaño) |
| `win.py` | Utilidades de Windows con ctypes (ventanas, inactividad, portapapeles, papelera) |

## Privacidad

Todo se queda en tu PC. No hay conexiones de red.

## Licencia

Código bajo **GNU GPL v3.0** (ver [LICENSE](LICENSE)). El archivo `fenn.py` es el SDK de plugins de Fenn,
distribuido bajo licencia MIT (ver [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Plugin no oficial: no está afiliado a Fenn ni a sus autores.
