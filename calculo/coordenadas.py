"""Transformações de coordenadas e fatores de volume."""

import numpy as np


def jacobiano_cartesiano():
    return 1.0


def elemento_volume_cartesiano(dx, dy, dz):
    passos = np.asarray((dx, dy, dz), dtype=np.float64)

    if not np.all(np.isfinite(passos)) or np.any(passos <= 0):
        raise ValueError("Os passos devem ser positivos e finitos.")

    with np.errstate(over="ignore", under="ignore"):
        dv = float(np.prod(passos) * abs(jacobiano_cartesiano()))

    if not np.isfinite(dv) or dv <= 0:
        raise ValueError("Elemento de volume fora da faixa numérica suportada.")

    return dv


def cilindricas_para_cartesianas(r, theta, z):
    """Converte coordenadas cilíndricas em cartesianas."""

    r, theta, z = np.broadcast_arrays(
        np.asarray(r, dtype=np.float64),
        np.asarray(theta, dtype=np.float64),
        np.asarray(z, dtype=np.float64),
    )

    x = r * np.cos(theta)
    y = r * np.sin(theta)

    return np.stack((x, y, z), axis=-1)


def jacobiano_cilindrico(r):
    """Fator de volume cilíndrico: |J| = r."""

    r = np.asarray(r, dtype=np.float64)

    if not np.all(np.isfinite(r)) or np.any(r < 0):
        raise ValueError(
            "A coordenada radial deve ser finita e não negativa."
        )

    return r


def esfericas_para_cartesianas(s, theta, phi):
    """Converte coordenadas esféricas em cartesianas.

    theta: ângulo azimutal no plano xy.
    phi: ângulo polar medido a partir do eixo z positivo.
    """

    s, theta, phi = np.broadcast_arrays(
        np.asarray(s, dtype=np.float64),
        np.asarray(theta, dtype=np.float64),
        np.asarray(phi, dtype=np.float64),
    )

    x = s * np.sin(phi) * np.cos(theta)
    y = s * np.sin(phi) * np.sin(theta)
    z = s * np.cos(phi)

    return np.stack((x, y, z), axis=-1)


def jacobiano_esferico(s, phi):
    """Fator de volume esférico: |J| = s² sen(phi)."""

    s, phi = np.broadcast_arrays(
        np.asarray(s, dtype=np.float64),
        np.asarray(phi, dtype=np.float64),
    )

    if not np.all(np.isfinite(s)) or np.any(s < 0):
        raise ValueError(
            "A coordenada radial deve ser finita e não negativa."
        )

    if (
        not np.all(np.isfinite(phi))
        or np.any(phi < 0)
        or np.any(phi > np.pi)
    ):
        raise ValueError(
            "O ângulo polar deve estar entre 0 e pi."
        )

    return s**2 * np.sin(phi)
