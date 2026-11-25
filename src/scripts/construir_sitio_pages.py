"""Arma la carpeta del sitio de GitHub Pages a partir de los mapas de maps/.

Copia cada HTML de maps/ a la carpeta de salida, le agrega un <title> si no
tiene y genera una portada index.html con enlaces a todos los mapas. Un mapa
nuevo aparece en la portada sin tocar este archivo; MAPAS solo agrega un
nombre y una descripción legibles.

No depende de ningún usuario: el enlace al repositorio se arma con las
variables GITHUB_SERVER_URL y GITHUB_REPOSITORY que define GitHub Actions, así
que sigue funcionando si el repositorio cambia de dueño.

Uso local:
    python src/scripts/construir_sitio_pages.py --salida _site
"""

import argparse
import html
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

MAPAS = {
    "mapa_tiempos_totales_rutas_gtfs.html": (
        "Isócronas desde la estación",
        "Zonas alcanzables en transporte público de 5 a 60 minutos desde la "
        "Estación Corregidora o desde cualquier parada. Permite cambiar el "
        "escenario (P80, P50 o GTFS) y la penalización por transbordo.",
    ),
    "mapa_demanda_potencial.html": (
        "Demanda potencial",
        "Población de la malla geoestadística del INEGI alrededor de las "
        "paradas que llegan a la estación. Un clic en cualquier punto muestra "
        "la ruta más rápida hacia Corregidora.",
    ),
    "mapa_rutas_qrobus.html": (
        "Rutas QroBus",
        "Rutas y paradas de QroBus con sus caminos mínimos hacia la estación "
        "y la clasificación P50/P80 de cada parada.",
    ),
    "mapa_paradas_sur_vias_30_min.html": (
        "Paradas al sur de las vías",
        "Paradas que llegan en menos de 30 minutos por el lado sur sin cruzar "
        "las vías, con un último tramo a pie de hasta 10 minutos.",
    ),
}

TITULO_SITIO = "Accesibilidad QroBus hacia la estación Corregidora"


def nombre_legible(archivo):
    """Nombre de respaldo para un mapa que no está en MAPAS."""
    base = re.sub(r"^mapa_", "", Path(archivo).stem).replace("_", " ")
    return base[:1].upper() + base[1:]


def agregar_titulo(contenido, titulo):
    """Inserta <title> en el <head> si el HTML no tiene uno con texto."""
    if re.search(r"<title>\s*[^<\s][^<]*</title>", contenido, flags=re.I):
        return contenido
    etiqueta = f"<title>{html.escape(titulo)}</title>"
    contenido, cambios = re.subn(
        r"<head([^>]*)>", rf"<head\1>\n    {etiqueta}", contenido, count=1, flags=re.I
    )
    return contenido if cambios else etiqueta + "\n" + contenido


def tarjeta(archivo, titulo, descripcion, tamano_mb):
    return f"""
      <a class="tarjeta" href="{html.escape(archivo)}">
        <h2>{html.escape(titulo)}</h2>
        <p>{html.escape(descripcion)}</p>
        <span class="meta">{html.escape(archivo)} · {tamano_mb:.1f} MB</span>
      </a>"""


def portada(tarjetas, enlace_repo, fecha):
    pie_repo = (
        f'<a href="{html.escape(enlace_repo)}">Código y datos en GitHub</a> · '
        if enlace_repo
        else ""
    )
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Mapas QroBus Corregidora</title>
  <style>
    :root {{
      --fondo: #f4f5f7; --tarjeta: #ffffff; --texto: #1f2430; --tenue: #4a5165;
      --borde: #d9dce3; --acento: #0b6e4f;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --fondo: #14161b; --tarjeta: #1e2129; --texto: #eceef2; --tenue: #b3b8c5;
        --borde: #343844; --acento: #4fc79b;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--fondo); color: var(--texto);
      font: 16px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    }}
    main {{ max-width: 960px; margin: 0 auto; padding: 40px 16px 24px; }}
    h1 {{ font-size: 1.75rem; line-height: 1.25; margin: 0 0 8px; }}
    .intro {{ color: var(--tenue); margin: 0 0 28px; max-width: 70ch; }}
    .rejilla {{ display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(min(280px, 100%), 1fr)); }}
    .meta {{ overflow-wrap: anywhere; }}
    .tarjeta {{
      display: block; padding: 20px; border-radius: 12px; text-decoration: none;
      background: var(--tarjeta); color: inherit; border: 1px solid var(--borde);
      transition: border-color .15s, transform .15s;
    }}
    .tarjeta:hover, .tarjeta:focus-visible {{ border-color: var(--acento); transform: translateY(-2px); }}
    .tarjeta h2 {{ font-size: 1.15rem; margin: 0 0 6px; color: var(--acento); }}
    .tarjeta p {{ margin: 0 0 12px; color: var(--tenue); }}
    .meta {{ font-size: .8rem; color: var(--tenue); }}
    footer {{ margin-top: 32px; font-size: .85rem; color: var(--tenue); }}
    footer a {{ color: var(--acento); }}
  </style>
</head>
<body>
  <main>
    <h1>{html.escape(TITULO_SITIO)}</h1>
    <p class="intro">Mapas interactivos del análisis de accesibilidad en transporte
    público hacia la estación Corregidora del Tren México–Querétaro, con datos GTFS
    de QroBus, tiempos observados en Google Maps y la malla geoestadística del INEGI.</p>
    <div class="rejilla">{"".join(tarjetas)}
    </div>
    <footer>{pie_repo}Actualizado el {fecha} · Mapa base © colaboradores de OpenStreetMap</footer>
  </main>
</body>
</html>
"""


def construir(origen, salida):
    # Primero los mapas conocidos en el orden de MAPAS; después los nuevos, por nombre.
    orden = {nombre: i for i, nombre in enumerate(MAPAS)}
    mapas = sorted(
        (p for p in origen.glob("*.html") if p.name != "index.html"),
        key=lambda p: (orden.get(p.name, len(orden)), p.name),
    )
    if not mapas:
        raise SystemExit(f"No hay mapas HTML en {origen}.")

    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir(parents=True)

    tarjetas = []
    for ruta in mapas:
        titulo, descripcion = MAPAS.get(ruta.name, (nombre_legible(ruta.name), ""))
        contenido = agregar_titulo(ruta.read_text(encoding="utf-8"), titulo)
        (salida / ruta.name).write_text(contenido, encoding="utf-8")
        tarjetas.append(tarjeta(ruta.name, titulo, descripcion, ruta.stat().st_size / 1e6))
        print(f"  {ruta.name}  ({titulo})")

    servidor = os.getenv("GITHUB_SERVER_URL", "https://github.com")
    repositorio = os.getenv("GITHUB_REPOSITORY")
    enlace_repo = f"{servidor}/{repositorio}" if repositorio else None
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    (salida / "index.html").write_text(portada(tarjetas, enlace_repo, fecha), encoding="utf-8")
    print(f"Sitio listo en {salida} con {len(mapas)} mapas.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--origen", type=Path, default=RAIZ / "maps")
    parser.add_argument("--salida", type=Path, default=RAIZ / "_site")
    args = parser.parse_args()
    construir(args.origen.resolve(), args.salida.resolve())


if __name__ == "__main__":
    main()
