import io
import zipfile
from datetime import date

import pytest

from src import descarga


def zip_en_memoria(archivos: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archivo_zip:
        for nombre, contenido in archivos.items():
            archivo_zip.writestr(nombre, contenido)
    return buffer.getvalue()


class RespuestaFalsa:
    def __init__(self, contenido: bytes):
        self.contenido = contenido

    def __enter__(self):
        return self

    def __exit__(self, *excepcion):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, tamano: int):
        for inicio in range(0, len(self.contenido), 7):
            yield self.contenido[inicio : inicio + 7]


@pytest.fixture
def servidor(monkeypatch):
    peticiones = []
    respuestas = {}

    def get(url, **opciones):
        peticiones.append((url, opciones))
        return RespuestaFalsa(respuestas[url])

    monkeypatch.setattr(descarga.requests, "get", get)
    return respuestas, peticiones


@pytest.mark.parametrize(("fecha", "mes"), [(date(2026, 11, 24), "202611"), (date(2026, 3, 5), "202603")])
def test_url_usa_el_mes_de_la_fecha(fecha, mes):
    assert descarga.url_zip("plataforma", fecha).endswith(f"_{mes}.zip")
    assert "sindicacion_1044" in descarga.url_zip("agregadas", fecha)


def test_descarga_con_user_agent_de_navegador(servidor, tmp_path):
    respuestas, peticiones = servidor
    respuestas["https://x/a.zip"] = zip_en_memoria({"a.atom": b"<feed/>"})

    destino = descarga.descargar_zip("https://x/a.zip", tmp_path / "a.zip")

    assert zipfile.is_zipfile(destino)
    assert "Chrome" in peticiones[0][1]["headers"]["User-Agent"]
    assert not (tmp_path / "a.zip.part").exists()


def test_bloqueo_del_waf_es_un_error(servidor, tmp_path):
    respuestas, _ = servidor
    respuestas["https://x/a.zip"] = b"<html><title>Request Rejected</title></html>"

    with pytest.raises(descarga.DescargaRechazada, match="Request Rejected"):
        descarga.descargar_zip("https://x/a.zip", tmp_path / "a.zip")
    assert list(tmp_path.iterdir()) == []


def test_no_vuelve_a_descargar_un_zip_valido(servidor, tmp_path):
    _, peticiones = servidor
    destino = tmp_path / "a.zip"
    destino.write_bytes(zip_en_memoria({"a.atom": b"<feed/>"}))

    descarga.descargar_zip("https://x/a.zip", destino)

    assert peticiones == []


def test_extrae_solo_atoms_y_sustituye_los_anteriores(tmp_path):
    zip_mensual = tmp_path / "m.zip"
    zip_mensual.write_bytes(zip_en_memoria({"sub/uno.atom": b"1", "dos.atom": b"2", "leeme.txt": b"x"}))
    carpeta = tmp_path / "plataforma"
    carpeta.mkdir()
    (carpeta / "viejo.atom").write_bytes(b"0")

    atoms = descarga.extraer_atoms(zip_mensual, carpeta)

    assert [p.name for p in atoms] == ["dos.atom", "uno.atom"]


def test_descargar_las_dos_fuentes(servidor, tmp_path):
    respuestas, _ = servidor
    fecha = date(2026, 11, 24)
    for fuente in ("plataforma", "agregadas"):
        respuestas[descarga.url_zip(fuente, fecha)] = zip_en_memoria({f"{fuente}.atom": b"<feed/>"})

    atoms = descarga.descargar(fecha, tmp_path)

    assert {fuente: [p.name for p in rutas] for fuente, rutas in atoms.items()} == {
        "plataforma": ["plataforma.atom"],
        "agregadas": ["agregadas.atom"],
    }
    assert (tmp_path / "plataforma_202611.zip").exists()
