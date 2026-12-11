"""Ponte entre integrais dupla e tripla por pontos médios."""
from numbers import Integral, Real
import math
import numpy as np

RESOLUCOES = (10, 20, 40)


def validar_parametros(raio, altura, resolucao):
    for valor in (raio, altura):
        if (isinstance(valor, (bool, np.bool_)) or not isinstance(valor, Real)
                or not np.isfinite(valor) or valor <= 0):
            raise ValueError("Raio e altura devem ser positivos e finitos.")
    if (isinstance(resolucao, (bool, np.bool_)) or not isinstance(resolucao, Integral)
            or resolucao not in RESOLUCOES):
        raise ValueError("Escolha n = 10, 20 ou 40.")
    return float(raio), float(altura), int(resolucao)


def integrar_paraboloide(raio, altura, resolucao):
    R, H, n = validar_parametros(raio, altura, resolucao)
    dr, dt = R/n, 2*np.pi/n
    r, theta = np.meshgrid((np.arange(n)+.5)*dr,
                           (np.arange(n)+.5)*dt, indexing="ij")
    x, y = r*np.cos(theta), r*np.sin(theta)
    f = H*(1-(r/R)**2)
    area = r*dr*dt
    # Dupla: integramos a altura sobre a base polar.
    pesos_dupla = f*area
    v2 = float(np.sum(pesos_dupla, dtype=np.float64))
    # Tripla: t=z/f(r) em [0,1]; J efetivo = r*f(r).
    t = (np.arange(n)+.5)/n
    z = f[..., None]*t
    dz = f/n
    pesos_tripla = np.broadcast_to((area*dz)[..., None], (n,n,n)).copy()
    v3 = float(np.sum(pesos_tripla, dtype=np.float64))
    if not np.isfinite([v2,v3]).all() or min(v2,v3) <= 0:
        raise ValueError("Dimensões fora da faixa numérica suportada.")
    # Centro geométrico (igual ao centro de massa para densidade uniforme).
    centro2 = (float(np.sum(x*pesos_dupla)/v2),
               float(np.sum(y*pesos_dupla)/v2),
               float(np.sum((f/2)*pesos_dupla)/v2))
    centro3 = (float(np.sum(x[...,None]*pesos_tripla)/v3),
               float(np.sum(y[...,None]*pesos_tripla)/v3),
               float(np.sum(z*pesos_tripla)/v3))
    ref = math.pi*R**2*H/2
    if not np.isfinite((ref,*centro2,*centro3)).all() or ref <= 0:
        raise ValueError("Referência ou centro fora da faixa numérica suportada.")
    return dict(parametros=dict(raio=R, altura=H, resolucao=n),
                dupla=dict(volume=v2, centro=centro2, amostras=n**2,
                           erro=abs(v2-ref)/ref),
                tripla=dict(volume=v3, centro=centro3, amostras=n**3,
                            erro=abs(v3-ref)/ref),
                referencia=dict(volume=ref, centro=(0.,0.,H/3)),
                diferenca=abs(v2-v3)/ref,
                grade=dict(r=r, theta=theta, x=x, y=y, altura=f, area=area,
                           dz=dz, z=z, pesos_dupla=pesos_dupla, pesos_tripla=pesos_tripla))


def inspecionar_coluna(resultado, i, j):
    n = resultado['parametros']['resolucao']
    if any(isinstance(k, (bool,np.bool_)) or not isinstance(k,Integral) or not 0<=k<n
           for k in (i,j)):
        raise ValueError("Índices fora da grade.")
    g = resultado['grade']
    return dict(r=float(g['r'][i,j]), theta=float(g['theta'][i,j]),
                x=float(g['x'][i,j]), y=float(g['y'][i,j]), altura=float(g['altura'][i,j]),
                area=float(g['area'][i,j]), dz=float(g['dz'][i,j]),
                dupla=float(g['pesos_dupla'][i,j]),
                tripla=float(np.sum(g['pesos_tripla'][i,j,:])),
                z=g['z'][i,j,:].copy(), pesos=g['pesos_tripla'][i,j,:].copy())


def refinamento_paraboloide(resultado):
    p = resultado['parametros']
    linhas = []
    for n in RESOLUCOES:
        q = resultado if n == p['resolucao'] else integrar_paraboloide(p['raio'],p['altura'],n)
        linhas.append(dict(n=n, dupla=q['dupla']['volume'], tripla=q['tripla']['volume'],
                           erro_dupla=100*q['dupla']['erro'], erro_tripla=100*q['tripla']['erro'],
                           diferenca=100*q['diferenca']))
    return linhas
