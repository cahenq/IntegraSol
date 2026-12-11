"""Modelos de densidade do IntegraSol, avaliados nos pontos médios."""
from numbers import Real
import numpy as np


def parametros_densidade(modelo_densidade="constante", a=0.0):
    if modelo_densidade not in ("constante", "linear"):
        raise ValueError("Modelo de densidade desconhecido.")
    if (isinstance(a, (bool, np.bool_)) or not isinstance(a, Real)
            or not np.isfinite(a) or not -0.9 <= a <= 0.9):
        raise ValueError("O coeficiente a deve estar entre -0,9 e 0,9.")
    if modelo_densidade == "constante":
        if a != 0:
            raise ValueError("Densidade constante não utiliza coeficiente a.")
        return {}
    return {"modelo_densidade": "linear", "a": float(a)}


def avaliar_densidade(pontos, parametros):
    """Densidade em kg/m³ em cada ponto cartesiano da grade."""
    p = parametros
    rho0 = p["densidade"]
    z = pontos[..., 2]
    if p.get("modelo_densidade", "constante") == "constante":
        return np.full(z.shape, rho0, dtype=np.float64)
    a = p["a"]
    solido = p.get("solido", "esfera")
    if solido == "esfera":
        fator = 1 + a * (z / p["raio"])
    else:
        h = p["lado"] if solido == "cubo" else p["altura"]
        fator = 2 + a * (2 * (z / h) - 1)
    rho = rho0 * fator
    if not np.all(np.isfinite(rho)) or np.any(rho <= 0):
        raise ValueError("Densidade fora da faixa numérica suportada.")
    return rho
