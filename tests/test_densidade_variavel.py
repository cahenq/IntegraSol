"""Regressões e referências independentes para densidade variável."""
import math
import numpy as np
import pytest
from calculo.integracao import integrar_cartesiano, integrar_curvilineo, inspecionar_celula
from calculo.validacao import validar_resultado, estudo_refinamento_cartesiano

CASOS = [
    ("cubo", None, {"lado": 2}),
    ("esfera", None, {"raio": 2}),
    ("esfera", "esferico", {"raio": 2}),
    ("cilindro", None, {"raio": 2, "altura": 3}),
    ("cilindro", "cilindrico", {"raio": 2, "altura": 3}),
    ("cone", None, {"raio": 2, "altura": 3}),
    ("cone", "cilindrico", {"raio": 2, "altura": 3}),
]


def executar(solido, sistema, dimensoes, **extras):
    p = dict(solido=solido, densidade=1000, resolucao=40, **dimensoes, **extras)
    if sistema:
        return integrar_curvilineo(sistema=sistema, **p)
    return integrar_cartesiano(**p)


@pytest.mark.parametrize("solido,sistema,dimensoes", CASOS)
@pytest.mark.parametrize("a", [-0.8, 0.0, 0.8])
def test_modelos_lineares(solido, sistema, dimensoes, a):
    base = executar(solido, sistema, dimensoes)
    r = executar(solido, sistema, dimensoes, modelo_densidade="linear", a=a)
    g = r["grandezas"]
    grade = r["discretizacao"]
    assert g["volume"] == base["grandezas"]["volume"]
    np.testing.assert_array_equal(grade["pesos"], base["discretizacao"]["pesos"])
    assert np.all(grade["densidades"] > 0)
    assert g["massa"] == pytest.approx(np.sum(grade["densidades"] * grade["pesos"]))
    c = inspecionar_celula(r, 20, 20, 20)
    z = c["ponto"][2]
    if solido == "esfera":
        rho = 1000 * (1 + a * z / 2)
        massa = 1000 * 32 * math.pi / 3
        centro = (0, 0, 2*a/5)
    else:
        h = 2 if solido == "cubo" else 3
        rho = 1000 * (2 + a * (2*z/h - 1))
        if solido == "cubo":
            massa = 16000
            centro = (1, 1, 1+a/6)
        elif solido == "cilindro":
            massa = 24000 * math.pi
            centro = (0, 0, 1.5+a/4)
        else:
            massa = 4000 * math.pi * (2-a/2)
            centro = (0, 0, 0.75+9*a/(40*(2-a/2)))
    assert c["densidade"] == pytest.approx(rho)
    assert c["contribuicao_massa"] == pytest.approx(rho*c["peso"])
    v = validar_resultado(r)
    assert v["massa_referencia"] == pytest.approx(massa)
    np.testing.assert_allclose(v["centro_referencia"], centro, atol=1e-12)
    assert g["massa"] == pytest.approx(massa, rel=0.01)
    np.testing.assert_allclose(g["centro_massa"], centro, atol=0.02, rtol=0)
    if sistema == "esferico":
        assert v["erro_massa_relativo"] < 0.001
        assert v["erro_centro_normalizado"] < 0.001


@pytest.mark.parametrize("a", [-1, 1, float("nan"), float("inf"), True, "0.5"])
def test_coeficiente_invalido(a):
    with pytest.raises(ValueError):
        executar("esfera", "esferico", {"raio": 2}, modelo_densidade="linear", a=a)


def test_modelo_invalido():
    with pytest.raises(ValueError):
        executar("cubo", None, {"lado": 2}, modelo_densidade="outro")


def test_refinamento_linear():
    r = executar("esfera", "esferico", {"raio": 2}, modelo_densidade="linear", a=0.8)
    linhas = estudo_refinamento_cartesiano(r)
    assert [l["n"] for l in linhas] == [10, 20, 40]
    for l in linhas:
        assert l["massa"] == pytest.approx(1000*l["volume"], rel=1e-12)
    assert linhas[-1]["massa"] == r["grandezas"]["massa"]


def test_cores_densidade():
    from interface.visualizacao import criar_pontos_amostragem
    r = executar("esfera", "esferico", {"raio": 2}, modelo_densidade="linear", a=0.8)
    ids = np.array([0, 39, 1000])
    trace = criar_pontos_amostragem(r, ids)
    np.testing.assert_allclose(trace.marker.color, r["discretizacao"]["densidades"].ravel()[ids])
    assert trace.marker.showscale


def test_interface_linear():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()
    assert not app.exception
    app.selectbox(key="sistema").set_value("esferico").run()
    app.selectbox(key="modelo_densidade").set_value("linear").run()
    app.slider(key="a").set_value(0.8).run()
    app.sidebar.button[0].click().run()
    assert not app.exception
    r = app.session_state["resultado"]
    assert r["parametros"]["a"] == pytest.approx(0.8)
    assert r["grandezas"]["centro_massa"][2] == pytest.approx(0.32, abs=0.002)
    app.slider(key="a").set_value(-0.8).run()
    assert not app.exception
    assert len(app.warning) == 1
    assert app.session_state["resultado"]["parametros"]["a"] == pytest.approx(0.8)
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["grandezas"]["centro_massa"][2] < 0
    app.sidebar.button[1].click().run()
    assert not app.exception
    assert app.session_state["resultado"]["parametros"] == dict(raio=2., densidade=1., resolucao=40)
