import json
from pathlib import Path

import longitud

from .test_schema import _informe_minimo_valido


def _noticia_de(n_palabras: int) -> dict:
    return {
        "id": "2026-S48-eeuu-01",
        "hilo_id": "algo-2026",
        "titulo": "",
        "texto": " ".join(["palabra"] * n_palabras),
        "por_que_importa": "",
        "confianza": "una_fuente",
        "relevancia_espana_ue": "media",
        "fuentes": [
            {
                "url": "https://www.reuters.com/a",
                "medio": "Reuters",
                "nivel": 2,
                "fecha": "2026-11-25",
                "idioma": "en",
            }
        ],
        "cifras": [],
    }


def _informe_con_modulo_eeuu(n_palabras: int) -> dict:
    informe = _informe_minimo_valido()
    informe["modulos"]["eeuu"] = {"sin_novedades": False, "noticias": [_noticia_de(n_palabras)]}
    return informe


def test_main_sale_0_aunque_el_modulo_este_en_recortar(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(longitud, "DATA_DIR", tmp_path)
    carpeta = tmp_path / "2026-S48"
    carpeta.mkdir()
    # 200 palabras >> 110 * 1.25 (límite y margen reales de config/modulos.yaml): RECORTAR.
    (carpeta / "informe.json").write_text(json.dumps(_informe_con_modulo_eeuu(200)))

    codigo = longitud.main(["--semana", "2026-S48", "--archivo", "informe"])

    assert codigo == 0


def test_main_sale_1_si_no_existe_el_archivo(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(longitud, "DATA_DIR", tmp_path)

    codigo = longitud.main(["--semana", "2026-S48", "--archivo", "informe"])

    assert codigo == 1


def test_main_lee_borrador_cuando_se_pide(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(longitud, "DATA_DIR", tmp_path)
    carpeta = tmp_path / "2026-S48"
    carpeta.mkdir()
    (carpeta / "borrador.json").write_text(json.dumps(_informe_con_modulo_eeuu(20)))

    codigo = longitud.main(["--semana", "2026-S48", "--archivo", "borrador"])

    assert codigo == 0
