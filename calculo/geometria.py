
"""Domínios geométricos e pertencimento dos sólidos."""

from numbers import Real

import numpy as np


def validar_dimensao(valor, nome="Dimensão"):
    if isinstance(valor, (bool, np.bool_)) or not isinstance(valor, Real):
        raise ValueError(f"{nome} deve ser um número real.")

    if not np.isfinite(valor) or valor <= 0:
        raise ValueError(f"{nome} deve ser positiva e finita.")

    return float(valor)


def validar_raio(raio):
    return validar_dimensao(raio, "Raio")


# Esfera

def obter_limites_esfera(raio):
    raio = validar_raio(raio)
    return ((-raio, raio),) * 3


def pertence_esfera(pontos, raio):
    raio = validar_raio(raio)
    pontos = np.asarray(pontos, dtype=np.float64)

    return np.sum((pontos / raio) ** 2, axis=-1) <= 1.0


# Cubo

def obter_limites_cubo(lado):
    lado = validar_dimensao(lado, "Lado")
    return ((0.0, lado),) * 3


def pertence_cubo(pontos, lado):
    lado = validar_dimensao(lado, "Lado")
    pontos = np.asarray(pontos, dtype=np.float64)

    return np.all(
        (pontos >= 0) & (pontos <= lado),
        axis=-1
    )


# Cilindro

def obter_limites_cilindro(raio, altura):
    raio = validar_raio(raio)
    altura = validar_dimensao(altura, "Altura")

    return (
        (-raio, raio),
        (-raio, raio),
        (0.0, altura)
    )


def pertence_cilindro(pontos, raio, altura):
    raio = validar_raio(raio)
    altura = validar_dimensao(altura, "Altura")

    pontos = np.asarray(pontos, dtype=np.float64)
    x, y, z = np.moveaxis(pontos, -1, 0)

    return (
        ((x / raio)**2 + (y / raio)**2 <= 1)
        & (z >= 0)
        & (z <= altura)
    )


# Cone

def obter_limites_cone(raio, altura):
    return obter_limites_cilindro(raio, altura)


def pertence_cone(pontos, raio, altura):
    raio = validar_raio(raio)
    altura = validar_dimensao(altura, "Altura")

    pontos = np.asarray(pontos, dtype=np.float64)
    x, y, z = np.moveaxis(pontos, -1, 0)

    raio_local = 1 - z / altura

    return (
        ((x / raio)**2 + (y / raio)**2 <= raio_local**2)
        & (z >= 0)
        & (z <= altura)
    )
