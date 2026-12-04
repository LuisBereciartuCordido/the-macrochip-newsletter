#!/usr/bin/env python3
"""Informa, módulo a módulo, de cuánto se pasa del límite de palabras.

Uso:
    python scripts/longitud.py --semana AAAA-Sww --archivo borrador|informe

Puramente informativo: nunca bloquea nada por motivos de longitud (por
eso termina siempre en 0, salvo que no pueda leer el archivo o la
configuración) — el recorte en sí lo hace la Routine con criterio
editorial, en dos momentos del flujo semanal (TAREA_SEMANAL.md): tras la
redacción, sobre borrador.json, y tras la verificación, sobre
informe.json (el verificador también puede alargar un módulo).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import yaml

from briefing.validacion import estado_longitud_modulos

log = logging.getLogger("longitud")

RAIZ = Path(__file__).resolve().parent.parent
DATA_DIR = RAIZ / "data"
CONFIG_DIR = RAIZ / "config"


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semana", required=True, help="Semana ISO a revisar (AAAA-Sww)")
    parser.add_argument(
        "--archivo",
        required=True,
        choices=("borrador", "informe"),
        help="Qué fichero de data/<semana>/ revisar",
    )
    args = parser.parse_args(argv)

    try:
        ruta = DATA_DIR / args.semana / f"{args.archivo}.json"
        informe = json.loads(ruta.read_text())
        config_modulos = yaml.safe_load((CONFIG_DIR / "modulos.yaml").read_text())
        modulos_cfg = config_modulos["modulos"]
        margen = config_modulos["margen_longitud"]
    except Exception as exc:
        log.error("No se pudo leer %s.json o config/modulos.yaml: %s", args.archivo, exc)
        return 1

    estados = estado_longitud_modulos(informe, modulos_cfg, margen)
    if not estados:
        log.info("Ningún módulo con novedades en %s.json.", args.archivo)
        return 0

    for id_modulo, info in estados.items():
        linea = (
            f"{id_modulo}: {info['palabras']} palabras "
            f"(límite {info['limite']}, margen {info['margen']:.0%}) -> {info['estado']}"
        )
        if info["estado"] == "RECORTAR":
            linea += f" (sobran {info['sobran']} palabras respecto al límite)"
        log.info(linea)

    return 0


if __name__ == "__main__":
    sys.exit(main())
