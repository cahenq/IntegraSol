"""Integração da interface com os sólidos cartesianos."""
import numpy as np
import pytest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from calculo.integracao import integrar_cartesiano, inspecionar_celula
from calculo.validacao import estudo_refinamento_cartesiano
from interface.visualizacao import criar_visualizacao_solido

APP = Path(__file__).resolve().parents[1] / "app.py"
CASOS = [("cubo", {"lado": 2}), ("cilindro", {"raio": 2, "altura": 3}),
         ("cone", {"raio": 2, "altura": 3})]


@pytest.mark.parametrize("solido,dimensoes", CASOS)
def test_cena_solido(solido, dimensoes):
    r = integrar_cartesiano(solido, 1, 40, **dimensoes)
    pesos = r["discretizacao"]["pesos"].copy()
    celula = inspecionar_celula(r, 0, 0, 0)
    figura, total = criar_visualizacao_solido(r, celula)
    assert 1 <= total <= 3000
    assert figura.layout.scene.aspectmode == "data"
    for eixo, (lo, hi) in zip("xyz", r["discretizacao"]["limites"]):
        a, b = figura.layout.scene[eixo + "axis"].range
        assert a < lo and b > hi
    assert figura.data[-1].x[0] == celula["ponto"][0]
    np.testing.assert_array_equal(pesos, r["discretizacao"]["pesos"])


@pytest.mark.parametrize("solido,dimensoes", CASOS)
def test_refinamento_solido(solido, dimensoes):
    r = integrar_cartesiano(solido, 2, 20, **dimensoes)
    linhas = estudo_refinamento_cartesiano(r)
    assert [l["n"] for l in linhas] == [10, 20, 40]
    assert linhas[1]["volume"] == r["grandezas"]["volume"]
    for l in linhas:
        assert l["massa"] == pytest.approx(2*l["volume"])
        assert l["referencia_volume"] == linhas[0]["referencia_volume"]


def test_troca_solido_e_restauracao():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    app.sidebar.button[0].click().run()
    assert not app.exception
    app.selectbox(key="solido").set_value("cubo").run()
    assert not app.exception
    assert len(app.warning) == 1
    assert app.session_state["resultado"]["parametros"].get("solido", "esfera") == "esfera"
    app.number_input(key="lado").set_value(2.0).run()
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["grandezas"]["volume"] == pytest.approx(8)
    for solido in ("cilindro", "cone"):
        app.selectbox(key="solido").set_value(solido).run()
        app.sidebar.button[0].click().run()
        assert not app.exception
        assert app.session_state["resultado"]["parametros"]["solido"] == solido
    app.sidebar.button[1].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["parametros"] == dict(raio=2., densidade=1., resolucao=40)
    assert len(app.warning) == 0
