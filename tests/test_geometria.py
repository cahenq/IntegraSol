import numpy as np
import pytest

from calculo.geometria import (
    validar_dimensao,
    obter_limites_cubo,
    obter_limites_cilindro,
    obter_limites_cone,
    pertence_cubo,
    pertence_cilindro,
    pertence_cone,
)


@pytest.mark.parametrize(
    "valor",
    [0, -1, float("nan"), float("inf"), True, "2"]
)
def test_dimensoes_invalidas(valor):
    with pytest.raises(ValueError):
        validar_dimensao(valor)


def test_limites_cubo():
    assert obter_limites_cubo(2) == (
        (0, 2), (0, 2), (0, 2)
    )


def test_pertencimento_cubo():
    pontos = [
        [0, 0, 0],
        [1, 1, 1],
        [2, 2, 2],
        [3, 1, 1],
        [-1, 0, 0],
    ]

    np.testing.assert_array_equal(
        pertence_cubo(pontos, 2),
        [True, True, True, False, False]
    )


def test_limites_cilindro():
    assert obter_limites_cilindro(2, 3) == (
        (-2, 2), (-2, 2), (0, 3)
    )


def test_pertencimento_cilindro():
    pontos = [
        [0, 0, 0],
        [2, 0, 1],
        [0, 0, 3],
        [2, 2, 1],
        [0, 0, 4],
    ]

    np.testing.assert_array_equal(
        pertence_cilindro(pontos, 2, 3),
        [True, True, True, False, False]
    )


def test_limites_cone():
    assert obter_limites_cone(2, 3) == (
        (-2, 2), (-2, 2), (0, 3)
    )


def test_pertencimento_cone():
    pontos = [
        [2, 0, 0],
        [1, 0, 1.5],
        [0, 0, 3],
        [1.1, 0, 1.5],
        [0, 0, 4],
    ]

    np.testing.assert_array_equal(
        pertence_cone(pontos, 2, 3),
        [True, True, True, False, False]
    )
