from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "cpv_72_solo_en_lote.atom"


@pytest.mark.xfail(raises=ImportError, strict=True, reason="pendiente de F2-T2 (parser) y F3-T1 (filtro)")
def test_cpv_72_solo_en_un_lote_cuenta_como_tematica():
    from src.filtro import es_tematica
    from src.parser import leer_atom

    (licitacion,) = leer_atom(FIXTURE, fuente="plataforma")

    assert licitacion.id_entry.endswith("/8453222")
    assert "72315200" in licitacion.cpvs
    assert es_tematica(licitacion)
