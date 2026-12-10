import os
import shutil
import sys

import yt_dlp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# Mejor audio disponible; si no hay un flujo solo de audio, cae al mejor
# archivo en general (de ahí se extrae el audio igual).
FORMAT = "bestaudio/best"


def find_ffmpeg() -> str | None:
    """ffmpeg del sistema si existe; si no, el que trae imageio-ffmpeg."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def find_deno() -> str | None:
    """deno instalado por pip (extra `deno` de yt-dlp) o presente en el PATH."""
    try:
        import deno

        return deno.find_deno_bin()
    except Exception:
        return shutil.which("deno")


def build_ydl_opts(progress_hook=None) -> dict:
    opts = {
        "format": FORMAT,
        "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "windowsfilenames": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    ffmpeg = find_ffmpeg()
    if ffmpeg:
        opts["ffmpeg_location"] = ffmpeg

    deno = find_deno()
    if deno:
        opts["js_runtimes"] = {"deno": {"path": deno}}

    if progress_hook:
        opts["progress_hooks"] = [progress_hook]

    return opts


def friendly_error(message: str) -> str:
    """Agrega una pista útil a los errores más comunes."""
    hint = ""
    low = message.lower()
    if "not available" in low or "sign in" in low or "403" in low or "n challenge" in low:
        hint = (
            "\n\nSi el video abre bien en el navegador, casi seguro es porque "
            "yt-dlp está desactualizado (YouTube cambia seguido). Cerrá esta "
            "ventana y volvé a abrir el programa con 'Abrir Convertidor.bat': "
            "lo actualiza solo. O ejecutá: pip install -U -r requirements.txt"
            "\n\nSi el video es privado, con restricción de edad/país o fue "
            "borrado, no se puede descargar."
        )
    return message + hint


def download_mp3(url: str, progress_hook=None) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with yt_dlp.YoutubeDL(build_ydl_opts(progress_hook)) as ydl:
        ydl.download([url])


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else input("Pega el link de YouTube: ").strip()

    if not url:
        print("No ingresaste ninguna URL.")
        sys.exit(1)

    try:
        download_mp3(url)
    except yt_dlp.utils.DownloadError as error:
        print(f"No se pudo descargar el audio: {friendly_error(str(error))}")
        sys.exit(1)

    print(f"Descarga completa. Revisa la carpeta '{OUTPUT_DIR}'.")


if __name__ == "__main__":
    main()
