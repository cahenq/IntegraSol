"""Referências independentes; nunca produzem os resultados do integrador."""

import math

from .integracao import RESOLUCOES, integrar_esfera, validar_parametros
from .geometria import validar_raio


def volume_analitico_esfera(raio):
    return 4.0 * math.pi * validar_raio(raio) ** 3 / 3.0


def massa_analitica_esfera(raio, densidade):
    parametros = validar_parametros(raio, densidade, 10)
    return parametros["densidade"] * volume_analitico_esfera(parametros["raio"])


def erro_absoluto(valor, referencia):
    return abs(valor - referencia)


def erro_relativo(valor, referencia):
    """Fração (não porcentagem); referência zero não possui erro relativo."""
    if referencia == 0:
        return None
    return erro_absoluto(valor, referencia) / abs(referencia)



def obter_referencias_analiticas(parametros):
    solido = parametros.get("solido", "esfera")
    densidade = parametros["densidade"]

    if solido == "esfera":
        raio = parametros["raio"]

        volume = volume_analitico_esfera(raio)
        centro = (0.0, 0.0, 0.0)
        escala = raio

    elif solido == "cubo":
        lado = parametros["lado"]

        volume = lado ** 3
        centro = (lado / 2,) * 3
        escala = lado

    elif solido == "cilindro":
        raio = parametros["raio"]
        altura = parametros["altura"]

        volume = math.pi * raio ** 2 * altura
        centro = (0.0, 0.0, altura / 2)
        escala = max(raio, altura)

    elif solido == "cone":
        raio = parametros["raio"]
        altura = parametros["altura"]

        volume = math.pi * raio ** 2 * altura / 3
        centro = (0.0, 0.0, altura / 4)
        escala = max(raio, altura)

    else:
        raise ValueError(f"Sólido desconhecido: {solido}")

    return {
        "volume": volume,
        "massa": densidade * volume,
        "centro": centro,
        "escala": escala,
    }


def validar_resultado(resultado):
    p = resultado["parametros"]
    g = resultado["grandezas"]

    ref = obter_referencias_analiticas(p)

    volume = ref["volume"]
    massa = ref["massa"]
    centro = ref["centro"]

    erro_centro = math.dist(
        g["centro_massa"], centro
    )

    return {
        "volume_referencia": volume,
        "massa_referencia": massa,
        "centro_referencia": centro,

        "erro_volume_absoluto": erro_absoluto(
            g["volume"], volume
        ),

        "erro_volume_relativo": erro_relativo(
            g["volume"], volume
        ),

        "erro_massa_absoluto": erro_absoluto(
            g["massa"], massa
        ),

        "erro_massa_relativo": erro_relativo(
            g["massa"], massa
        ),

        "erro_centro_absoluto": erro_centro,

        "erro_centro_normalizado": (
            erro_centro / ref["escala"]
        ),
    }


def estudo_refinamento(raio, densidade, resultado_atual=None):
    linhas = []
    for n in RESOLUCOES:
        parametros = validar_parametros(raio, densidade, n)
        if resultado_atual is not None and resultado_atual["parametros"] == parametros:
            resultado = resultado_atual
        else:
            resultado = integrar_esfera(raio, densidade, n)
        g, s, v = (resultado["grandezas"], resultado["estatisticas"],
                   validar_resultado(resultado))
        linhas.append({"n": n, "candidatos": s["candidatos"], "aceitos": s["aceitos"],
                       "volume": g["volume"], "massa": g["massa"],
                       "referencia_volume": v["volume_referencia"],
                       "erro_absoluto": v["erro_volume_absoluto"],
                       "erro_percentual": 100 * v["erro_volume_relativo"]})
    return linhas


def estudo_refinamento_cartesiano(resultado_atual):
    """Reutiliza a execução atual e mantém a geometria e a densidade fixas."""
    from .integracao import integrar_cartesiano, integrar_curvilineo

    p = resultado_atual["parametros"]
    if "solido" not in p:
        return estudo_refinamento(p["raio"], p["densidade"], resultado_atual)
    integrar = integrar_curvilineo if "sistema" in p else integrar_cartesiano
    linhas = []
    for n in RESOLUCOES:
        resultado = (resultado_atual if n == p["resolucao"]
                     else integrar(**dict(p, resolucao=n)))
        g, s = resultado["grandezas"], resultado["estatisticas"]
        v = validar_resultado(resultado)
        linhas.append({"n": n, "candidatos": s["candidatos"], "aceitos": s["aceitos"],
                       "volume": g["volume"], "massa": g["massa"],
                       "referencia_volume": v["volume_referencia"],
                       "erro_absoluto": v["erro_volume_absoluto"],
                       "erro_percentual": 100 * v["erro_volume_relativo"]})
    return linhas
