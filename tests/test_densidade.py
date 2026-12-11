import numpy as np
import pytest
from calculo.integracao import integrar_cartesiano


@pytest.mark.parametrize("densidade", [0.001, 1.2, 500, 1000, 2700, 7850, 19300, 22590])
@pytest.mark.parametrize("solido,parametros", [
    ("cubo", {"lado": 2}), ("esfera", {"raio": 2}),
    ("cilindro", {"raio": 2, "altura": 3}), ("cone", {"raio": 2, "altura": 3}),
])
def test_densidades_fisicas(solido, parametros, densidade):
    base = integrar_cartesiano(solido, 1, 40, **parametros)["grandezas"]
    g = integrar_cartesiano(solido, densidade, 40, **parametros)["grandezas"]
    assert g["volume"] == pytest.approx(base["volume"])
    assert g["massa"] == pytest.approx(base["volume"] * densidade)
    np.testing.assert_allclose(g["centro_massa"], base["centro_massa"], atol=1e-10)
    np.testing.assert_allclose(g["momentos"], np.array(base["momentos"]) * densidade,
                               atol=1e-8, rtol=1e-10)
