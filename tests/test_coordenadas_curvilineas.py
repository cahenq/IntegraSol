import numpy as np
import pytest

from calculo.coordenadas import (
    cilindricas_para_cartesianas,
    esfericas_para_cartesianas,
    jacobiano_cilindrico,
    jacobiano_esferico,
)


@pytest.mark.parametrize(
    "r,theta,z,esperado",
    [
        (2, 0, 1, (2, 0, 1)),
        (2, np.pi / 2, 1, (0, 2, 1)),
        (2, np.pi, 0, (-2, 0, 0)),
        (0, np.pi, 3, (0, 0, 3)),
    ],
)
def test_transformacao_cilindrica(r, theta, z, esperado):
    np.testing.assert_allclose(
        cilindricas_para_cartesianas(r, theta, z),
        esperado,
        atol=1e-12,
    )


@pytest.mark.parametrize(
    "s,theta,phi,esperado",
    [
        (2, 0, 0, (0, 0, 2)),
        (2, 0, np.pi / 2, (2, 0, 0)),
        (2, np.pi / 2, np.pi / 2, (0, 2, 0)),
        (2, 0, np.pi, (0, 0, -2)),
    ],
)
def test_transformacao_esferica(s, theta, phi, esperado):
    np.testing.assert_allclose(
        esfericas_para_cartesianas(s, theta, phi),
        esperado,
        atol=1e-12,
    )


def test_jacobiano_cilindrico():
    np.testing.assert_allclose(
        jacobiano_cilindrico([0, 1, 2, 3]),
        [0, 1, 2, 3],
    )


def test_jacobiano_esferico():
    np.testing.assert_allclose(
        jacobiano_esferico(
            [1, 2, 3], np.pi / 2
        ),
        [1, 4, 9],
    )


def test_transformacao_cilindrica_vetorizada():
    pontos = cilindricas_para_cartesianas(
        [1, 2],
        [0, np.pi / 2],
        3,
    )

    assert pontos.shape == (2, 3)

    np.testing.assert_allclose(
        pontos,
        [[1, 0, 3], [0, 2, 3]],
        atol=1e-12,
    )


def test_transformacao_esferica_vetorizada():
    pontos = esfericas_para_cartesianas(
        [1, 2],
        0,
        [0, np.pi / 2],
    )

    assert pontos.shape == (2, 3)

    np.testing.assert_allclose(
        pontos,
        [[0, 0, 1], [2, 0, 0]],
        atol=1e-12,
    )


@pytest.mark.parametrize(
    "r",
    [-1, float("nan"), float("inf")],
)
def test_raio_cilindrico_invalido(r):
    with pytest.raises(ValueError):
        jacobiano_cilindrico(r)


@pytest.mark.parametrize(
    "s,phi",
    [
        (-1, 1),
        (1, -1),
        (1, 4),
        (float("nan"), 1),
        (1, float("inf")),
    ],
)
def test_parametros_esfericos_invalidos(s, phi):
    with pytest.raises(ValueError):
        jacobiano_esferico(s, phi)
