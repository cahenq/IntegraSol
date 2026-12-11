"""Leituras pedagógicas de uma execução; não substituem a integração."""
from numbers import Integral
import numpy as np
from . import integracao, validacao


def eixo_camadas(resultado):
    """Camadas crescentes de s (esférico) ou z (demais sistemas)."""
    return (0, "s") if resultado["parametros"].get("sistema") == "esferico" else (2, "z")


def acumulados_por_camada(resultado):
    grade = resultado["discretizacao"]
    eixo, nome = eixo_camadas(resultado)
    def acumular(valores):
        camadas = np.moveaxis(valores, eixo, 0)
        return np.r_[0., np.cumsum(camadas.sum(axis=(1, 2), dtype=np.float64))]
    return {"eixo": nome, "volume": acumular(grade["pesos"]),
            "massa": acumular(grade["contribuicoes"]),
            "aceitos": acumular(grade["mascara"])}


def indices_parciais(resultado, camadas, limite=3000):
    n = resultado["parametros"]["resolucao"]
    if isinstance(camadas, (bool, np.bool_)) or not isinstance(camadas, Integral) or not 0 <= camadas <= n:
        raise ValueError("Quantidade de camadas inválida.")
    if isinstance(limite, (bool, np.bool_)) or not isinstance(limite, Integral) or limite < 1:
        raise ValueError("Limite visual inválido.")
    grade = resultado["discretizacao"]
    eixo, _ = eixo_camadas(resultado)
    filtro = np.arange(n).reshape(tuple(n if k == eixo else 1 for k in range(3))) < camadas
    indices = np.flatnonzero((grade["mascara"] & filtro).ravel())
    if len(indices) > limite:
        indices = indices[np.linspace(0, len(indices)-1, limite, dtype=int)]
    return indices


def comparar_sistemas(resultado):
    """Mesmas dimensões, densidade e n; apenas o sistema muda."""
    p = dict(resultado["parametros"])
    solido = p.setdefault("solido", "esfera")
    atual = p.pop("sistema", "cartesiano")
    sistemas = ["cartesiano"]
    if solido != "cubo":
        sistemas.append("esferico" if solido == "esfera" else "cilindrico")
    linhas = []
    for sistema in sistemas:
        if sistema == atual:
            r = resultado
        elif sistema == "cartesiano":
            r = integracao.integrar_cartesiano(**p)
        else:
            r = integracao.integrar_curvilineo(sistema=sistema, **p)
        g, e = r["grandezas"], r["estatisticas"]
        v = validacao.validar_resultado(r)
        linhas.append(dict(sistema=sistema, volume=g["volume"], massa=g["massa"],
                           centro=g["centro_massa"], candidatos=e["candidatos"], aceitos=e["aceitos"],
                           erro_volume=100*v["erro_volume_relativo"], erro_massa=100*v["erro_massa_relativo"],
                           erro_centro=v["erro_centro_absoluto"]))
    return linhas
