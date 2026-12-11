"""Experiência dupla/tripla, isolada do laboratório principal."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from calculo.paraboloide import integrar_paraboloide, inspecionar_coluna, refinamento_paraboloide
from interface import design
from interface.componentes import numero


def criar_cena(resultado, i, j, modo):
    p, g = resultado['parametros'], resultado['grade']
    R,H,n = p['raio'],p['altura'],p['resolucao']
    r,t = np.meshgrid(np.linspace(0,R,35),np.linspace(0,2*np.pi,70))
    x,y = r*np.cos(t),r*np.sin(t)
    fig = go.Figure(go.Surface(x=x,y=y,z=H*(1-(r/R)**2),opacity=.26,
                   colorscale=[[0,design.MINERAL],[1,design.MINERAL]],showscale=False,
                   name='Paraboloide',hoverinfo='skip',showlegend=True))
    fig.add_trace(go.Surface(x=x,y=y,z=np.zeros_like(x),opacity=.13,
                  colorscale=[[0,design.MINERAL],[1,design.MINERAL]],showscale=False,
                  name='Base circular',hoverinfo='skip',showlegend=True))
    if modo == 'dupla':
        fig.add_trace(go.Scatter3d(x=g['x'].ravel(),y=g['y'].ravel(),z=g['altura'].ravel(),
                      mode='markers',marker=dict(size=2,color=design.MINERAL,opacity=.55),
                      name='Alturas dos pontos médios (n²)'))
    else:
        ids = np.linspace(0,n**3-1,min(n**3,3000),dtype=int)
        ii,jj,kk = np.unravel_index(ids,(n,n,n))
        fig.add_trace(go.Scatter3d(x=g['x'][ii,jj],y=g['y'][ii,jj],z=g['z'][ii,jj,kk],
                      mode='markers',marker=dict(size=2,color=design.MINERAL,opacity=.55),
                      name='Amostras tridimensionais'))
    c=inspecionar_coluna(resultado,i,j)
    # Arestas do setor polar extrudido até a altura do ponto médio (aproximação).
    dr,dt=R/n,2*np.pi/n
    rr=[max(0,c['r']-dr/2),min(R,c['r']+dr/2)]
    tt=[c['theta']-dt/2,c['theta']+dt/2]
    linhas=[[],[],[]]
    def adicionar(r,t,z):
        x,y,z=np.broadcast_arrays(np.asarray(r)*np.cos(t),np.asarray(r)*np.sin(t),z)
        for l,a in zip(linhas,(x,y,z)): l.extend(a.ravel().tolist()+[None])
    for z in (0,c['altura']):
        for rad in rr: adicionar(rad,np.linspace(*tt,24),z)
        for ang in tt: adicionar(np.linspace(*rr,2),ang,z)
    for rad in rr:
        for ang in tt: adicionar(rad,ang,[0,c['altura']])
    fig.add_trace(go.Scatter3d(x=linhas[0],y=linhas[1],z=linhas[2],mode='lines',
                  line=dict(color=design.COBRE,width=5),name='Coluna aproximada'))
    if modo=='tripla':
        fig.add_trace(go.Scatter3d(x=[c['x']]*n,y=[c['y']]*n,z=c['z'],mode='markers',
                      marker=dict(color=design.COBRE,size=4),name='Pontos da coluna'))
    design.estilizar_cena(fig)
    fig.update_layout(scene=dict(aspectmode='data',xaxis=dict(title='x (m)',range=[-1.12*R,1.12*R]),
                      yaxis=dict(title='y (m)',range=[-1.12*R,1.12*R]),
                      zaxis=dict(title='z (m)',range=[-.12*H,1.12*H])),
                      uirevision=str((R,H,n,modo)))
    return fig


def renderizar():
    st.header('Da integral dupla à tripla')
    st.write('Uma mesma região, duas formas de construir o volume. Compare a soma de alturas sobre uma base circular com a soma de células em três dimensões.')
    st.caption('Experiência independente dos parâmetros da barra lateral. A densidade é uniforme; o centro apresentado é geométrico.')
    st.latex(r'E=\{(x,y,z):x^2+y^2\le R^2,\;0\le z\le H(1-(x^2+y^2)/R^2)\}')
    with st.container(border=True):
        c1,c2,c3=st.columns(3)
        R=c1.number_input('Raio da base R (m)',.5,3.,2.,.1,key='parab_raio')
        H=c2.number_input('Altura máxima H (m)',.5,5.,4.,.1,key='parab_altura')
        n=c3.select_slider('Subdivisões por direção',options=[10,20,40],value=20,key='parab_n')
        if st.button('Comparar integrais',key='parab_calcular',type='primary'):
            try:
                q=integrar_paraboloide(R,H,n)
                st.session_state['parab_resultado']=q
                st.session_state['parab_refinamento']=refinamento_paraboloide(q)
                st.session_state['parab_i']=n//2
                st.session_state['parab_j']=n//2
            except ValueError as e: st.error(str(e))
    dupla,tripla=st.columns(2)
    with dupla:
        st.subheader('Integral dupla · polares')
        st.latex(r'V=\int_0^{2\pi}\int_0^R H(1-r^2/R^2)r\,dr\,d\theta')
        st.caption('Uma contribuição de volume por ponto da base.')
    with tripla:
        st.subheader('Integral tripla · cilíndricas')
        st.latex(r'V=\int_0^{2\pi}\int_0^R\int_0^{H(1-r^2/R^2)}r\,dz\,dr\,d\theta')
        st.caption('Cada coluna é subdividida na direção vertical.')
    q=st.session_state.get('parab_resultado')
    if q is None:
        st.info('Escolha as dimensões e clique em Comparar integrais para visualizar a região e os resultados reais.')
        return
    p=q['parametros']; n=p['resolucao']
    if p!=dict(raio=R,altura=H,resolucao=st.session_state['parab_n']):
        st.info('Alterações pendentes nesta experiência. Os resultados abaixo ainda são da última comparação.')
    st.caption(f"Execução exibida: R = {numero(p['raio'],2)} m · H = {numero(p['altura'],2)} m · n = {n}")
    a,b,c=st.columns(3)
    a.metric('Volume · dupla (m³)',numero(q['dupla']['volume']))
    b.metric('Volume · tripla (m³)',numero(q['tripla']['volume']))
    c.metric('Referência analítica (m³)',numero(q['referencia']['volume']))
    st.write(f"Amostras: {q['dupla']['amostras']} (dupla) e {q['tripla']['amostras']} (tripla). Diferença relativa à referência: {numero(100*q['diferenca'])}%.")
    st.caption('As duas somas compartilham a grade polar. A integral em z de 1 é exata pelo ponto médio; por isso seus volumes coincidem até arredondamento, embora o erro radial permaneça.')
    vis,cont=st.columns([2.8,1],gap='small')
    with cont:
        st.subheader('Inspecionar coluna')
        modo=st.radio('Representação',['dupla','tripla'],format_func=lambda x: 'Alturas (dupla)' if x=='dupla' else 'Células (tripla)',key='parab_modo')
        i=int(st.number_input('Índice radial i',0,n-1,key='parab_i'))
        j=int(st.number_input('Índice angular j',0,n-1,key='parab_j'))
        col=inspecionar_coluna(q,i,j)
        st.write(f"r = {numero(col['r'])} m; θ = {numero(col['theta'])} rad")
        st.metric('Altura local (m)',numero(col['altura']))
        st.metric('Área aproximada (m²)',numero(col['area']))
        st.metric('Passo vertical (m)',numero(col['dz']))
        st.metric('Peso da coluna (m³)',numero(col['dupla']))
    with vis:
        st.plotly_chart(criar_cena(q,i,j,modo),width='stretch',theme=None,key='parab_cena',config={'displaylogo':False,'scrollZoom':True})
        st.caption('Superfície de referência e amostras reais. A coluna laranja utiliza a altura no ponto médio; não é um recorte exato da superfície. Até 3.000 pontos da grade tripla são desenhados.')
    st.latex(r'\Delta V_{ij}^{(2)}=f(r_i)r_i\Delta r\Delta\theta=\sum_k r_i\Delta r\Delta\theta\Delta z_i')
    st.write(f"Coluna pela dupla: {numero(col['dupla'])} m³; soma das células pela tripla: {numero(col['tripla'])} m³.")
    with st.expander('Contribuições individuais da coluna'):
        st.dataframe([{'k':k,'z (m)':float(z),'ΔV (m³)':float(w)} for k,(z,w) in enumerate(zip(col['z'],col['pesos']))],hide_index=True,width='stretch')
    st.subheader('Validação e refinamento')
    st.latex(r'V_{ref}=\pi R^2H/2,\qquad \bar z_{ref}=H/3')
    st.write(f"Centro z: dupla {numero(q['dupla']['centro'][2])} m; tripla {numero(q['tripla']['centro'][2])} m; referência {numero(q['referencia']['centro'][2])} m.")
    linhas=st.session_state['parab_refinamento']
    st.dataframe([{'n':l['n'],'Dupla (m³)':l['dupla'],'Tripla (m³)':l['tripla'],'Erro dupla (%)':l['erro_dupla'],'Erro tripla (%)':l['erro_tripla'],'Diferença (%)':l['diferenca']} for l in linhas],hide_index=True,width='stretch')
    fig=go.Figure()
    for chave,nome,cor,dash in [('erro_dupla','Dupla',design.MINERAL,'solid'),('erro_tripla','Tripla',design.COBRE,'dash')]:
        fig.add_trace(go.Scatter(x=[l['n'] for l in linhas],y=[l[chave] for l in linhas],name=nome,mode='lines+markers',line=dict(color=cor,dash=dash)))
    fig.update_layout(template='plotly_white',height=300,xaxis=dict(title='n',tickvals=[10,20,40]),yaxis=dict(title='Erro de volume (%)',rangemode='tozero'),margin=dict(l=30,r=15,t=10,b=35))
    st.plotly_chart(fig,width='stretch',key='parab_convergencia',config={'displaylogo':False})
    st.caption('As curvas podem se sobrepor: o erro radial é compartilhado pelos dois métodos.')
