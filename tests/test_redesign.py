"""Regressões da tela inicial e da organização visual do laboratório."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest
from interface.design import criar_previa, limites_fisicos

APP = Path(__file__).resolve().parents[1] / "app.py"


@pytest.mark.parametrize("p", [
    {"raio": 2},
    {"solido": "cubo", "lado": 2},
    {"solido": "cilindro", "raio": 2, "altura": 3},
    {"solido": "cone", "raio": 2, "altura": 3},
])
def test_previa_geometrica(p):
    figura = criar_previa(p)
    assert figura.layout.scene.aspectmode == "data"
    assert figura.layout.showlegend is False
    assert len(figura.data) >= 2
    for eixo, (lo, hi) in zip("xyz", limites_fisicos(p)):
        a,b = figura.layout.scene[eixo + "axis"].range
        assert a < lo and b > hi


def test_inicio_com_previa_e_sem_integracao(monkeypatch):
    from calculo import integracao
    def proibido(*args, **kwargs):
        raise AssertionError("A prévia não deve executar o integrador")
    for nome in ("integrar_esfera", "integrar_cartesiano", "integrar_curvilineo"):
        monkeypatch.setattr(integracao, nome, proibido)
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    assert app.session_state["resultado"] is None
    assert len(app.get("plotly_chart")) == 1
    assert any("Sobre o projeto" == tab.label for tab in app.tabs)
    app.selectbox(key="solido").set_value("cone").run()
    assert not app.exception
    assert app.session_state["resultado"] is None
    assert len(app.get("plotly_chart")) == 1


def test_laboratorio_mantem_resultado_e_navegacao():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["grandezas"]["volume"] == pytest.approx(33.552)
    assert len(app.get("plotly_chart")) == 2
    app.number_input(key="raio").set_value(1.0).run()
    assert not app.exception
    assert len(app.warning) == 1
    assert app.session_state["resultado"]["parametros"]["raio"] == 2
    app.sidebar.button[1].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["parametros"] == dict(raio=2., densidade=1., resolucao=40)
    assert not app.warning
