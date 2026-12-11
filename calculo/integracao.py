
"""Integração múltipla pelo método dos pontos médios."""

from numbers import Integral, Real
from time import perf_counter

import numpy as np

from .coordenadas import (
    elemento_volume_cartesiano,
    jacobiano_cartesiano,
)

from .densidade import avaliar_densidade, parametros_densidade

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
        pesos = grade.get("pesos")

        if pesos is None:
            pesos = calcular_pesos(
                grade["mascara"],
                grade["passos"],
            )

        densidades = avaliar_densidade(grade["pontos"], parametros)
        contribuicoes = calcular_contribuicoes(pesos, densidades)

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
        densidades=densidades,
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
    modelo_densidade="constante",
    a=0.0,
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

    parametros.update(parametros_densidade(modelo_densidade, a))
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

    if "coordenadas_parametricas" in grade:
        return inspecionar_celula_curvilinea(resultado, indices)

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
        "densidade": float(grade["densidades"][indices]) if "densidades" in grade else parametros["densidade"],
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


def gerar_grade_curvilinea(solido, sistema, raio, altura, n):
    """Constrói amostras e pesos em coordenadas curvilíneas."""

    from .coordenadas import (
        cilindricas_para_cartesianas,
        esfericas_para_cartesianas,
        jacobiano_cilindrico,
        jacobiano_esferico,
    )

    if sistema == "cilindrico" and solido == "cilindro":
        limites = (
            (0.0, raio),
            (0.0, 2 * np.pi),
            (0.0, altura),
        )
        nomes = ("r", "theta", "z")

    elif sistema == "cilindrico" and solido == "cone":
        limites = (
            (0.0, 1.0),
            (0.0, 2 * np.pi),
            (0.0, altura),
        )
        nomes = ("u", "theta", "z")

    elif sistema == "esferico" and solido == "esfera":
        limites = (
            (0.0, raio),
            (0.0, 2 * np.pi),
            (0.0, np.pi),
        )
        nomes = ("s", "theta", "phi")

    else:
        raise ValueError(
            "Sistema de coordenadas incompatível com o sólido."
        )

    eixos = [
        gerar_pontos_medios(a, b, n)
        for a, b in limites
    ]

    passos = tuple(
        (b - a) / n for a, b in limites
    )

    a, b, c = np.meshgrid(
        *eixos, indexing="ij"
    )

    coordenadas_parametricas = np.stack(
        (a, b, c), axis=-1
    )

    if sistema == "cilindrico":

        if solido == "cone":
            raio_local = raio * (1 - c / altura)

            r = a * raio_local

            jacobiano_geometrico = jacobiano_cilindrico(r)

            # Mudança adicional r = u * raio_local.
            jacobiano = jacobiano_geometrico * raio_local

        else:
            r = a

            jacobiano_geometrico = jacobiano_cilindrico(r)
            jacobiano = jacobiano_geometrico

        pontos = cilindricas_para_cartesianas(r, b, c)

        coordenadas_curvilineas = np.stack(
            (r, b, c), axis=-1
        )

    else:
        pontos = esfericas_para_cartesianas(a, b, c)

        jacobiano = jacobiano_esferico(a, c)
        jacobiano_geometrico = jacobiano

        coordenadas_curvilineas = coordenadas_parametricas

    mascara = np.ones(
        (n, n, n), dtype=bool
    )

    pesos = jacobiano * np.prod(passos)

    return {
        "sistema": sistema,
        "pontos": pontos,
        "coordenadas_curvilineas": coordenadas_curvilineas,
        "coordenadas_parametricas": coordenadas_parametricas,
        "nomes_parametros": nomes,
        "passos": passos,
        "mascara": mascara,
        "jacobiano": jacobiano,
        "jacobiano_geometrico": jacobiano_geometrico,
        "limites": limites,
        "pesos": pesos,
    }


def integrar_curvilineo(
    solido,
    sistema,
    densidade,
    resolucao,
    *,
    raio=None,
    altura=None,
    modelo_densidade="constante",
    a=0.0,
):
    """Integra um sólido em coordenadas curvilíneas."""

    inicio = perf_counter()

    combinacoes = {
        ("cilindro", "cilindrico"),
        ("cone", "cilindrico"),
        ("esfera", "esferico"),
    }

    if (solido, sistema) not in combinacoes:
        raise ValueError(
            "Sistema de coordenadas incompatível com o sólido."
        )

    densidade, resolucao = validar_densidade_resolucao(
        densidade, resolucao
    )

    raio = validar_raio(raio)

    parametros = {
        "solido": solido,
        "sistema": sistema,
        "raio": raio,
        "densidade": densidade,
        "resolucao": resolucao,
    }

    if solido in ("cilindro", "cone"):
        altura = validar_dimensao(altura, "Altura")
        parametros["altura"] = altura

    parametros.update(parametros_densidade(modelo_densidade, a))
    grade = gerar_grade_curvilinea(
        solido,
        sistema,
        raio,
        altura,
        resolucao,
    )

    return integrar_grade(parametros, grade, inicio)


def inspecionar_celula_curvilinea(resultado, indices):
    """Retorna os dados reais da contribuição curvilínea."""

    p = resultado["parametros"]
    grade = resultado["discretizacao"]

    n = p["resolucao"]
    i, j, k = indices

    ponto = grade["pontos"][indices]

    coordenadas = grade["coordenadas_curvilineas"][indices]

    amostra = grade["coordenadas_parametricas"][indices]

    passos = grade["passos"]

    jacobiano = float(grade["jacobiano"][indices])

    peso = float(grade["pesos"][indices])

    dm = float(grade["contribuicoes"][indices])

    limites = tuple(
        (float(q - h / 2), float(q + h / 2))
        for q, h in zip(amostra, passos)
    )

    return {
        "solido": p["solido"],
        "sistema": p["sistema"],
        "indices": indices,
        "indice_linear": (i * n + j) * n + k,
        "ponto": tuple(float(x) for x in ponto),
        "ponto_curvilineo": tuple(float(x) for x in coordenadas),
        "ponto_parametrico": tuple(float(x) for x in amostra),
        "nomes_parametros": grade["nomes_parametros"],
        "passos": passos,
        "jacobiano": jacobiano,
        "jacobiano_geometrico": float(
            grade["jacobiano_geometrico"][indices]
        ),
        "pertence": bool(grade["mascara"][indices]),
        "peso": peso,
        "dv_aproximado": jacobiano * float(np.prod(passos)),
        "densidade": float(grade["densidades"][indices]) if "densidades" in grade else p["densidade"],
        "contribuicao_massa": dm,
        "contribuicoes_momentos": tuple(
            float(x * dm) for x in ponto
        ),
        "limites_parametricos": limites,
    }
