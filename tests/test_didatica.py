"""Validação dos acumulados e do fluxo pedagógico."""
from pathlib import Path
import numpy as np
import pytest
from calculo import integracao, didatica

CASOS = [
    ("cubo", None, {"lado":2}), ("esfera", None, {"raio":2}),
    ("esfera", "esferico", {"raio":2}),
    ("cilindro", None, {"raio":2,"altura":3}),
    ("cilindro", "cilindrico", {"raio":2,"altura":3}),
    ("cone", None, {"raio":2,"altura":3}),
    ("cone", "cilindrico", {"raio":2,"altura":3}),
]

def executar(solido,sistema,dimensoes):
    p = dict(solido=solido,densidade=1000,resolucao=20,modelo_densidade="linear",a=.8,**dimensoes)
    return integracao.integrar_curvilineo(sistema=sistema, **p) if sistema else integracao.integrar_cartesiano(**p)

@pytest.mark.parametrize("solido,sistema,dimensoes", CASOS)
def test_acumulados_reais(solido,sistema,dimensoes):
    r = executar(solido,sistema,dimensoes)
    g = r["discretizacao"]
    d = didatica.acumulados_por_camada(r)
    eixo = 0 if sistema == "esferico" else 2
    for chave, origem in (("volume","pesos"),("massa","contribuicoes"),("aceitos","mascara")):
        assert len(d[chave]) == 21
        assert d[chave][0] == 0
        assert np.all(np.diff(d[chave]) >= 0)
        for k in (0,5,10,15,20):
            real = np.moveaxis(g[origem],eixo,0)[:k].sum()
            assert d[chave][k] == pytest.approx(real)
    assert d["volume"][-1] == pytest.approx(r["grandezas"]["volume"])
    assert d["massa"][-1] == pytest.approx(r["grandezas"]["massa"])
    assert len(didatica.indices_parciais(r,0)) == 0
    ids = didatica.indices_parciais(r,10,limite=300)
    assert len(ids) <= 300
    assert np.all(g["mascara"].ravel()[ids])
    assert np.all(np.unravel_index(ids,(20,20,20))[eixo] < 10)

@pytest.mark.parametrize("solido,sistema,dimensoes", CASOS)
def test_comparacao(solido,sistema,dimensoes):
    r = executar(solido,sistema,dimensoes)
    linhas = didatica.comparar_sistemas(r)
    assert len(linhas) == (1 if solido=="cubo" else 2)
    atual = next(l for l in linhas if l["sistema"] == (sistema or "cartesiano"))
    assert atual["volume"] == r["grandezas"]["volume"]
    for l in linhas:
        assert l["candidatos"] == 8000
        assert l["erro_volume"] < 1
        assert l["erro_massa"] < 2


def test_guiado_sem_novo_calculo(monkeypatch):
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=30).run()
    assert not app.exception
    app.sidebar.button[0].click().run()
    assert not app.exception
    def proibido(*a,**kw):
        raise AssertionError("Navegação não deve integrar novamente")
    for nome in ("integrar_esfera","integrar_cartesiano","integrar_curvilineo"):
        monkeypatch.setattr(integracao,nome,proibido)
    for etapa in ("2 · Integral","3 · Divisão","4 · Contribuição","5 · Soma","6 · Refinamento","1 · Modelo"):
        app.radio(key="etapa_guiada").set_value(etapa).run()
        assert not app.exception
        assert app.session_state["resultado"]["grandezas"]["volume"] == pytest.approx(33.552)
        if etapa == "5 · Soma":
            app.select_slider(key="percentual_guiado").set_value(100).run()
            assert not app.exception
