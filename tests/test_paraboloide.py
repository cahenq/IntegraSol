import math
import numpy as np
import pytest
from calculo.paraboloide import integrar_paraboloide, inspecionar_coluna, refinamento_paraboloide

@pytest.mark.parametrize('R,H',[(.5,1),(1,3),(2,4),(3,5)])
@pytest.mark.parametrize('n',[10,20,40])
def test_volume_centro(R,H,n):
    q=integrar_paraboloide(R,H,n)
    ref=math.pi*R**2*H/2
    for modo in ('dupla','tripla'):
        assert q[modo]['volume']==pytest.approx(ref,rel=.006 if n==10 else .005)
        np.testing.assert_allclose(q[modo]['centro'],(0,0,H/3),atol=H*.005)
    assert q['diferenca']<1e-12
    assert q['dupla']['amostras']==n**2
    assert q['tripla']['amostras']==n**3
    np.testing.assert_allclose(q['grade']['pesos_tripla'].sum(axis=2),q['grade']['pesos_dupla'],rtol=1e-12)

@pytest.mark.parametrize('i,j',[(0,0),(10,5),(19,19)])
def test_coluna(i,j):
    q=integrar_paraboloide(2,4,20)
    c=inspecionar_coluna(q,i,j)
    assert c['dupla']==pytest.approx(c['altura']*c['area'])
    assert c['tripla']==pytest.approx(c['dupla'])
    assert np.all(c['z']>0) and np.all(c['z']<c['altura'])
    assert np.all(c['pesos']>0)
    np.testing.assert_allclose(c['pesos'],c['area']*c['dz'])

@pytest.mark.parametrize('args',[(0,4,20),(2,-1,20),(float('nan'),4,20),(2,float('inf'),20),(True,4,20),(2,4,15),(2,4,20.0)])
def test_invalidos(args):
    with pytest.raises(ValueError): integrar_paraboloide(*args)

def test_refinamento():
    q=integrar_paraboloide(2,4,20)
    linhas=refinamento_paraboloide(q)
    assert [l['n'] for l in linhas]==[10,20,40]
    assert linhas[1]['dupla']==q['dupla']['volume']
    assert linhas[0]['erro_dupla']>linhas[1]['erro_dupla']>linhas[2]['erro_dupla']
    assert all(l['diferenca']<1e-10 for l in linhas)

def test_indice_invalido():
    q=integrar_paraboloide(2,4,20)
    with pytest.raises(ValueError): inspecionar_coluna(q,20,0)

def test_interface_paraboloide():
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=20).run()
    assert not app.exception
    assert app.session_state['resultado'] is None
    assert any(t.label=='Integral dupla e tripla' for t in app.tabs)
    app.button(key='parab_calcular').click().run()
    assert not app.exception
    q=app.session_state['parab_resultado']
    assert q['dupla']['volume']==pytest.approx(8*math.pi,rel=.005)
    assert app.session_state['resultado'] is None
    app.radio(key='parab_modo').set_value('tripla').run()
    assert not app.exception
    app.number_input(key='parab_raio').set_value(1.).run()
    assert not app.exception
    assert app.session_state['parab_resultado']['parametros']['raio']==2.
    app.button(key='parab_calcular').click().run()
    assert not app.exception
    assert app.session_state['parab_resultado']['parametros']['raio']==1.
