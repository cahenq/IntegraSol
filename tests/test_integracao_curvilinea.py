import math

import numpy as np
import pytest

from calculo.integracao import (
    integrar_curvilineo,
    inspecionar_celula,
)

from calculo.validacao import validar_resultado


CASOS = [
    (
        "cilindro", "cilindrico",
        {"raio": 2, "altura": 3},
        12 * math.pi,
        (0, 0, 1.5),
        1e-10,
    ),
    (
        "cone", "cilindrico",
        {"raio": 2, "altura": 3},
        4 * math.pi,
        (0, 0, 0.75),
        0.002,
    ),
    (
        "esfera", "esferico",
        {"raio": 2},
        32 * math.pi / 3,
        (0, 0, 0),
        0.001,
    ),
]


@pytest.mark.parametrize(
    "solido,sistema,parametros,volume,centro,tolerancia",
    CASOS,
)
def test_precisao_curvilinea(
    solido, sistema, parametros,
    volume, centro, tolerancia
):
    resultado = integrar_curvilineo(
        solido, sistema, 2, 20, **parametros
    )

    g = resultado["grandezas"]
    v = validar_resultado(resultado)

    assert g["volume"] == pytest.approx(
        volume, rel=tolerancia
    )

    assert g["massa"] == pytest.approx(
        2 * volume, rel=tolerancia
    )

    np.testing.assert_allclose(
        g["centro_massa"],
        centro,
        atol=tolerancia,
        rtol=0,
    )

    assert v["erro_volume_relativo"] <= tolerancia

    assert v["erro_centro_normalizado"] <= tolerancia

    assert resultado["estatisticas"]["candidatos"] == 8000
    assert resultado["estatisticas"]["aceitos"] == 8000


@pytest.mark.parametrize(
    "solido,sistema,parametros,volume,centro,tolerancia",
    CASOS,
)
def test_grade_e_inspecao(
    solido, sistema, parametros,
    volume, centro, tolerancia
):
    resultado = integrar_curvilineo(
        solido, sistema, 7850, 20, **parametros
    )

    grade = resultado["discretizacao"]
    celula = inspecionar_celula(resultado, 5, 5, 5)

    assert grade["pontos"].shape == (20, 20, 20, 3)

    assert grade["jacobiano"].shape == (20, 20, 20)

    assert np.all(grade["pesos"] > 0)

    np.testing.assert_allclose(
        grade["pesos"],
        grade["jacobiano"] * np.prod(grade["passos"]),
    )

    np.testing.assert_allclose(
        celula["ponto"],
        grade["pontos"][5, 5, 5],
    )

    assert celula["peso"] == pytest.approx(
        grade["pesos"][5, 5, 5]
    )

    assert celula["peso"] == pytest.approx(
        celula["jacobiano"] * np.prod(celula["passos"])
    )

    assert celula["contribuicao_massa"] == pytest.approx(
        7850 * celula["peso"]
    )

    assert celula["pertence"]


@pytest.mark.parametrize(
    "alteracoes",
    [
        {"solido": "cubo"},
        {"sistema": "esferico"},
        {"densidade": 0},
        {"resolucao": 15},
        {"altura": -1},
    ],
)
def test_parametros_invalidos(alteracoes):
    parametros = {
        "solido": "cilindro",
        "sistema": "cilindrico",
        "densidade": 1,
        "resolucao": 20,
        "raio": 2,
        "altura": 3,
    }

    parametros.update(alteracoes)

    with pytest.raises(ValueError):
        integrar_curvilineo(**parametros)


def test_discretizacao_adaptativa_cone():
    resultado = integrar_curvilineo(
        "cone", "cilindrico", 1, 20,
        raio=2, altura=3,
    )

    grade = resultado["discretizacao"]

    u, theta, z = np.moveaxis(
        grade["coordenadas_parametricas"], -1, 0
    )

    r = grade["coordenadas_curvilineas"][..., 0]

    raio_local = 2 * (1 - z / 3)

    np.testing.assert_allclose(
        r, u * raio_local
    )

    np.testing.assert_allclose(
        grade["jacobiano"],
        r * raio_local,
    )

    assert np.all(r < raio_local)
