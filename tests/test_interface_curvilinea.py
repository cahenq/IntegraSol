"""Regressões da interface curvilínea e da entrada de densidade."""
from pathlib import Path
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest
from calculo.integracao import integrar_curvilineo, inspecionar_celula
from calculo.validacao import estudo_refinamento_cartesiano
from interface.visualizacao import criar_visualizacao_solido

APP = Path(__file__).resolve().parents[1] / "app.py"
CASOS = [
    ("esfera", "esferico", {"raio": 2}),
    ("cilindro", "cilindrico", {"raio": 2, "altura": 3}),
    ("cone", "cilindrico", {"raio": 2, "altura": 3}),
]


@pytest.mark.parametrize("solido,sistema,dimensoes", CASOS)
def test_cena_curvilinea(solido, sistema, dimensoes):
    r = integrar_curvilineo(solido, sistema, 1, 20, **dimensoes)
    pesos = r["discretizacao"]["pesos"].copy()
    c = inspecionar_celula(r, 5, 5, 5)
    f, total = criar_visualizacao_solido(r, c)
    assert 1 <= total <= 3000
    assert f.layout.scene.aspectmode == "data"
    assert f.layout.scene.xaxis.range[0] < -2
    assert f.layout.scene.xaxis.range[1] > 2
    assert len(f.data[-2].x) == 12*26
    np.testing.assert_allclose([f.data[-1].x[0], f.data[-1].y[0], f.data[-1].z[0]], c["ponto"])
    np.testing.assert_array_equal(pesos, r["discretizacao"]["pesos"])
    f2, total2 = criar_visualizacao_solido(r, c, False)
    assert total2 == 1


@pytest.mark.parametrize("solido,sistema,dimensoes", CASOS)
def test_refinamento_curvilineo(solido, sistema, dimensoes):
    r = integrar_curvilineo(solido, sistema, 2, 20, **dimensoes)
    linhas = estudo_refinamento_cartesiano(r)
    assert [l["n"] for l in linhas] == [10,20,40]
    for l in linhas:
        ref = integrar_curvilineo(solido, sistema, 2, l["n"], **dimensoes)
        assert l["volume"] == pytest.approx(ref["grandezas"]["volume"])
        assert l["aceitos"] == l["n"]**3
        assert l["massa"] == pytest.approx(2*l["volume"])


def test_fluxo_curvilineo_e_restauracao():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    app.sidebar.button[0].click().run()
    app.selectbox(key="sistema").set_value("esferico").run()
    assert not app.exception
    assert len(app.warning) == 1
    assert "sistema" not in app.session_state["resultado"]["parametros"]
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["parametros"]["sistema"] == "esferico"
    assert app.session_state["resultado"]["grandezas"]["volume"] == pytest.approx(33.51369871)
    app.number_input(key="indice_i").set_value(0).run()
    assert not app.exception
    for solido in ("cilindro", "cone"):
        app.selectbox(key="solido").set_value(solido).run()
        assert not app.exception
        app.selectbox(key="sistema").set_value("cilindrico").run()
        app.sidebar.button[0].click().run()
        assert not app.exception
        assert app.session_state["resultado"]["parametros"]["sistema"] == "cilindrico"
    app.selectbox(key="solido").set_value("cubo").run()
    assert not app.exception
    assert app.selectbox(key="sistema").value == "cartesiano"
    app.sidebar.button[1].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["parametros"] == dict(raio=2.,densidade=1.,resolucao=40)
    assert not app.warning


def test_densidade_elevada_na_interface():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    app.selectbox(key="solido").set_value("cubo").run()
    app.number_input(key="lado").set_value(1.0).run()
    app.number_input(key="densidade").set_value(7850.0).run()
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["grandezas"]["massa"] == pytest.approx(7850)
