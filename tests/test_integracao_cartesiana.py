import math

import numpy as np
import pytest

from calculo.integracao import (
    integrar_cartesiano,
    integrar_esfera,
    inspecionar_celula,
)

from calculo.validacao import validar_resultado


@pytest.mark.parametrize(
    "solido,parametros,n,volume,centro,tolerancia",
    [
        (
            "cubo", {"lado": 2}, 4,
            8, (1, 1, 1), 1e-12
        ),
        (
            "cubo", {"lado": 2}, 10,
            8, (1, 1, 1), 1e-12
        ),
        (
            "esfera", {"raio": 2}, 40,
            32 * math.pi / 3,
            (0, 0, 0), 0.01
        ),
        (
            "cilindro", {"raio": 2, "altura": 3}, 40,
            12 * math.pi,
            (0, 0, 1.5), 0.01
        ),
        (
            "cone", {"raio": 2, "altura": 3}, 40,
            4 * math.pi,
            (0, 0, 0.75), 0.01
        ),
    ],
)
def test_propriedades_dos_solidos(
    solido, parametros, n, volume, centro, tolerancia
):
    resultado = integrar_cartesiano(
        solido, densidade=2, resolucao=n, **parametros
    )

    g = resultado["grandezas"]
    d = resultado["discretizacao"]

    assert g["volume"] == pytest.approx(
        volume, rel=tolerancia
    )

    assert g["massa"] == pytest.approx(
        2 * g["volume"]
    )

    np.testing.assert_allclose(
        g["centro_massa"],
        centro,
        atol=tolerancia,
    )

    assert d["pontos"].shape == (n, n, n, 3)

    assert np.all(
        d["pesos"][~d["mascara"]] == 0
    )

    validacao = validar_resultado(resultado)

    assert validacao["volume_referencia"] == pytest.approx(
        volume
    )

    assert validacao["massa_referencia"] == pytest.approx(
        2 * volume
    )

    assert validacao["erro_volume_relativo"] <= tolerancia


@pytest.mark.parametrize(
    "solido,parametros",
    [
        ("cubo", {"lado": 2}),
        ("esfera", {"raio": 2}),
        ("cilindro", {"raio": 2, "altura": 3}),
        ("cone", {"raio": 2, "altura": 3}),
    ],
)
def test_inspecao_generalizada(solido, parametros):
    resultado = integrar_cartesiano(
        solido, 1.5, 10, **parametros
    )

    celula = inspecionar_celula(resultado, 5, 5, 5)
    grade = resultado["discretizacao"]

    assert celula["solido"] == solido
    assert celula["jacobiano"] == 1

    assert celula["peso"] == grade["pesos"][5, 5, 5]

    assert celula["contribuicao_massa"] == pytest.approx(
        1.5 * celula["peso"]
    )


@pytest.mark.parametrize(
    "parametros",
    [
        {
            "solido": "inexistente",
            "densidade": 1,
            "resolucao": 10
        },
        {
            "solido": "cubo",
            "lado": 2,
            "densidade": 0,
            "resolucao": 10
        },
        {
            "solido": "cubo",
            "lado": 2,
            "densidade": 1,
            "resolucao": 15
        },
        {
            "solido": "cone",
            "raio": 2,
            "altura": -1,
            "densidade": 1,
            "resolucao": 10
        },
    ],
)
def test_parametros_invalidos(parametros):
    with pytest.raises(ValueError):
        integrar_cartesiano(**parametros)


def test_compatibilidade_esfera():
    original = integrar_esfera(2, 1, 40)

    novo = integrar_cartesiano(
        "esfera", 1, 40, raio=2
    )

    assert original["grandezas"] == novo["grandezas"]

    np.testing.assert_array_equal(
        original["discretizacao"]["pesos"],
        novo["discretizacao"]["pesos"],
    )
