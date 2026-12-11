
"""Integração cartesiana pelo método dos pontos médios."""

from numbers import Integral, Real
from time import perf_counter

import numpy as np

from .coordenadas import (
    elemento_volume_cartesiano,
    jacobiano_cartesiano,
)

from .geometria import (
    validar_raio,
    validar_dimensao,
    obter_limites_esfera,
    obter_limites_cubo,
    obter_limites_cilindro,
    obter_limites_cone,
    pertence_esfera,
    pertence_cubo,
    pertence_cilindro,
    pertence_cone,
)

RESOLUCOES = (10, 20, 40)
RESOLUCOES_CARTESIANAS = (4, 10, 20, 40)


def validar_densidade_resolucao(
    densidade, resolucao, permitidas=RESOLUCOES
):
    if (
        isinstance(densidade, (bool, np.bool_))
        or not isinstance(densidade, Real)
        or not np.isfinite(densidade)
        or densidade <= 0
    ):
        raise ValueError(
            "A densidade deve ser positiva e finita."
        )

    if (
        isinstance(resolucao, (bool, np.bool_))
        or not isinstance(resolucao, Integral)
        or resolucao not in permitidas
    ):
        raise ValueError(
            f"Escolha uma resolução entre {permitidas}."
        )

    return float(densidade), int(resolucao)


def validar_parametros(raio, densidade, resolucao):
    raio = validar_raio(raio)

    densidade, resolucao = validar_densidade_resolucao(
        densidade, resolucao
    )

    return {
        "raio": raio,
        "densidade": densidade,
        "resolucao": resolucao,
    }


def gerar_pontos_medios(inicio, fim, n):
    if (
        isinstance(n, (bool, np.bool_))
        or not isinstance(n, Integral)
        or n <= 0
    ):
        raise ValueError(
            "A quantidade de subdivisões deve ser inteira positiva."
        )

    if (
        not np.isfinite(inicio)
        or not np.isfinite(fim)
        or fim <= inicio
    ):
        raise ValueError(
            "Os limites devem ser finitos e crescentes."
        )

    passo = (fim - inicio) / n

    return inicio + (
        np.arange(n, dtype=np.float64) + 0.5
    ) * passo


def gerar_grade_cartesiana(limites, resolucao, pertence):
    eixos = [
        gerar_pontos_medios(inicio, fim, resolucao)
        for inicio, fim in limites
    ]

    passos = tuple(
        (fim - inicio) / resolucao
        for inicio, fim in limites
    )

    pontos = np.stack(
        np.meshgrid(*eixos, indexing="ij"),
        axis=-1,
    )

    return {
        "pontos": pontos,
        "passos": passos,
        "mascara": pertence(pontos),
        "jacobiano": jacobiano_cartesiano(),
        "limites": limites,
    }


def gerar_discretizacao(raio, resolucao):
    return gerar_grade_cartesiana(
        obter_limites_esfera(raio),
        resolucao,
        lambda pontos: pertence_esfera(pontos, raio),
    )


def calcular_pesos(mascara, passos):
    return mascara * elemento_volume_cartesiano(*passos)


def calcular_contribuicoes(pesos, densidade):
    return pesos * densidade


def calcular_volume(pesos):
    return float(np.sum(pesos, dtype=np.float64))


def calcular_massa(contribuicoes):
    return float(np.sum(contribuicoes, dtype=np.float64))


def calcular_momentos(pontos, contribuicoes):
    return tuple(
        float(
            np.sum(
                pontos[..., eixo] * contribuicoes,
                dtype=np.float64,
            )
        )
        for eixo in range(3)
    )


def calcular_centro_massa(momentos, massa):
    if not np.isfinite(massa) or massa <= 0:
        raise ValueError(
            "Massa positiva e finita é necessária para calcular o centro."
        )

    return tuple(float(q / massa) for q in momentos)


def integrar_grade(parametros, grade, inicio):
    with np.errstate(
        over="ignore",
        invalid="ignore",
        under="ignore",
    ):
        pesos = calcular_pesos(
            grade["mascara"],
            grade["passos"],
        )

        contribuicoes = calcular_contribuicoes(
            pesos,
            parametros["densidade"],
        )

        volume = calcular_volume(pesos)
        massa = calcular_massa(contribuicoes)

        momentos = calcular_momentos(
            grade["pontos"],
            contribuicoes,
        )

    if (
        not np.all(np.isfinite((volume, massa, *momentos)))
        or volume <= 0
    ):
        raise ValueError(
            "Parâmetros fora da faixa numérica suportada."
        )

    centro = calcular_centro_massa(momentos, massa)

    grade.update(
        pesos=pesos,
        contribuicoes=contribuicoes,
    )

    return {
        "parametros": parametros,
        "grandezas": {
            "volume": volume,
            "massa": massa,
            "momentos": momentos,
            "centro_massa": centro,
        },
        "discretizacao": grade,
        "estatisticas": {
            "candidatos": parametros["resolucao"] ** 3,
            "aceitos": int(
                np.count_nonzero(grade["mascara"])
            ),
            "tempo_execucao": perf_counter() - inicio,
        },
    }


def integrar_esfera(raio, densidade, resolucao):
    """Interface original, preservada por compatibilidade."""

    inicio = perf_counter()

    parametros = validar_parametros(
        raio, densidade, resolucao
    )

    grade = gerar_discretizacao(
        parametros["raio"],
        parametros["resolucao"],
    )

    return integrar_grade(parametros, grade, inicio)


def integrar_cartesiano(
    solido,
    densidade,
    resolucao,
    *,
    raio=None,
    altura=None,
    lado=None,
):
    """Integra um sólido em coordenadas cartesianas."""

    inicio = perf_counter()

    densidade, resolucao = validar_densidade_resolucao(
        densidade,
        resolucao,
        RESOLUCOES_CARTESIANAS,
    )

    parametros = {
        "solido": solido,
        "densidade": densidade,
        "resolucao": resolucao,
    }

    if solido == "esfera":
        raio = validar_raio(raio)

        limites = obter_limites_esfera(raio)

        def pertence(pontos):
            return pertence_esfera(pontos, raio)

        parametros["raio"] = raio

    elif solido == "cubo":
        lado = validar_dimensao(lado, "Lado")

        limites = obter_limites_cubo(lado)

        def pertence(pontos):
            return pertence_cubo(pontos, lado)

        parametros["lado"] = lado

    elif solido == "cilindro":
        raio = validar_raio(raio)
        altura = validar_dimensao(altura, "Altura")

        limites = obter_limites_cilindro(raio, altura)

        def pertence(pontos):
            return pertence_cilindro(
                pontos, raio, altura
            )

        parametros.update(raio=raio, altura=altura)

    elif solido == "cone":
        raio = validar_raio(raio)
        altura = validar_dimensao(altura, "Altura")

        limites = obter_limites_cone(raio, altura)

        def pertence(pontos):
            return pertence_cone(
                pontos, raio, altura
            )

        parametros.update(raio=raio, altura=altura)

    else:
        raise ValueError(f"Sólido desconhecido: {solido}")

    grade = gerar_grade_cartesiana(
        limites, resolucao, pertence
    )

    return integrar_grade(parametros, grade, inicio)


def inspecionar_celula(resultado, i, j, k):
    n = resultado["parametros"]["resolucao"]

    for indice in (i, j, k):
        if (
            isinstance(indice, (bool, np.bool_))
            or not isinstance(indice, Integral)
            or not 0 <= indice < n
        ):
            raise ValueError(
                f"Os índices devem ser inteiros entre 0 e {n - 1}."
            )

    indices = (int(i), int(j), int(k))

    grade = resultado["discretizacao"]
    parametros = resultado["parametros"]

    ponto = grade["pontos"][indices]
    dm = float(grade["contribuicoes"][indices])

    solido = parametros.get("solido", "esfera")

    celula = {
        "solido": solido,
        "indices": indices,
        "indice_linear": (i * n + j) * n + k,
        "ponto": tuple(float(x) for x in ponto),
        "passos": grade["passos"],
        "jacobiano": grade["jacobiano"],
        "pertence": bool(grade["mascara"][indices]),
        "peso": float(grade["pesos"][indices]),
        "dv_caixa": elemento_volume_cartesiano(
            *grade["passos"]
        ),
        "densidade": parametros["densidade"],
        "contribuicao_massa": dm,
        "contribuicoes_momentos": tuple(
            float(x * dm) for x in ponto
        ),
        "limites": tuple(
            (
                float(x - h / 2),
                float(x + h / 2),
            )
            for x, h in zip(ponto, grade["passos"])
        ),
    }

    if solido == "esfera":
        celula.update(
            distancia_quadrada=float(np.dot(ponto, ponto)),
            raio_quadrado=parametros["raio"] ** 2,
        )

    return celula
