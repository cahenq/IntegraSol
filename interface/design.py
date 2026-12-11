"""Apresentação editorial do laboratório. Não executa integração numérica."""
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from interface.componentes import NOMES, SISTEMAS, DOMINIOS, numero
from interface.visualizacao import criar_superficie_solido, configurar_cena

PETROLEO = "#203C48"
MINERAL = "#356A83"
COBRE = "#A5572E"
PAPEL = "#F5F4EF"
GRAFITE = "#26343B"
GRADE = "#D5DEE0"
REPOSITORIO = "https://github.com/cahenq/IntegraSol"
FAVICON = Path(__file__).with_name("assets") / "favicon.png"


def renderizar_cabecalho():
    st.html(Path(__file__).with_name("design.css"))
    with st.container(key="marca_integrasol"):
        st.caption("UNIVERSIDADE FEDERAL DE RONDÔNIA  /  CIÊNCIA DA COMPUTAÇÃO  /  CÁLCULO III")
        st.title("IntegraSol")
        st.markdown("Laboratório visual de integração múltipla")


def estilizar_cena(figura):
    """Ajustes visuais sem alterar dados, limites, aspecto ou índices."""
    eixo = dict(backgroundcolor="#F0F2EE", gridcolor=GRADE, zerolinecolor="#8C9EA5",
                tickfont=dict(color=GRAFITE, size=12), showbackground=True)
    figura.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", color=GRAFITE, size=13),
        margin=dict(l=0, r=0, t=0, b=8), height=590,
        legend=dict(orientation="h", y=-0.035, x=0, font=dict(size=12)),
        scene=dict(xaxis=eixo, yaxis=eixo, zaxis=eixo,
                   camera=dict(eye=dict(x=1.24, y=1.24, z=.92))),
    )
    return figura


def limites_fisicos(p):
    solido = p.get("solido", "esfera")
    if solido == "cubo":
        return ((0, p["lado"]),) * 3
    r = p["raio"]
    return ((-r, r), (-r, r), (-r, r) if solido == "esfera" else (0, p["altura"]))


def criar_previa(p):
    """Superfície de referência, sem pontos da integração nem resultado simulado."""
    figura = go.Figure(criar_superficie_solido(p))
    for trace in figura.data:
        trace.opacity = 0.24
        trace.showlegend = False
    # Meridianos/paralelos ou arestas reais da geometria, somente para orientação.
    solido = p.get("solido", "esfera")
    linhas = [[], [], []]

    def adicionar(x, y, z):
        for eixo, valores in enumerate((x, y, z)):
            linhas[eixo].extend(np.asarray(valores, dtype=float).tolist() + [None])

    t = np.linspace(0, 2*np.pi, 90)
    if solido == "esfera":
        r = p["raio"]
        for phi in np.linspace(0, np.pi, 9)[1:-1]:
            adicionar(r*np.sin(phi)*np.cos(t), r*np.sin(phi)*np.sin(t), np.full_like(t, r*np.cos(phi)))
        phi = np.linspace(0, np.pi, 80)
        for theta in np.linspace(0, 2*np.pi, 12, endpoint=False):
            adicionar(r*np.sin(phi)*np.cos(theta), r*np.sin(phi)*np.sin(theta), r*np.cos(phi))
    elif solido == "cubo":
        from itertools import product
        l = p["lado"]
        vertices = np.array(list(product((0, l), repeat=3)))
        for a in range(8):
            for b in range(a+1, 8):
                if (a ^ b) in (1, 2, 4):
                    adicionar(*vertices[[a,b]].T)
    else:
        r, h = p["raio"], p["altura"]
        for z in np.linspace(0, h, 8):
            radial = r*(1-z/h) if solido == "cone" else r
            adicionar(radial*np.cos(t), radial*np.sin(t), np.full_like(t, z))
        z = np.linspace(0, h, 30)
        radial = r*(1-z/h) if solido == "cone" else np.full_like(z, r)
        for theta in np.linspace(0, 2*np.pi, 12, endpoint=False):
            adicionar(radial*np.cos(theta), radial*np.sin(theta), z)
    figura.add_trace(go.Scatter3d(x=linhas[0], y=linhas[1], z=linhas[2], mode="lines",
                                 line=dict(color=MINERAL, width=2), hoverinfo="skip",
                                 showlegend=False, name="Geometria de referência"))
    configurar_cena(figura, 1, "previa-" + str(sorted(p.items())))
    estilizar_cena(figura)
    eixos = {}
    for eixo, (lo, hi) in zip("xyz", limites_fisicos(p)):
        margem = (hi-lo)*0.12
        eixos[eixo + "axis"] = dict(range=[lo-margem, hi+margem])
    figura.update_layout(height=440, showlegend=False, scene=dict(aspectmode="data", **eixos))
    return figura


def renderizar_inicio(p):
    solido = p.get("solido", "esfera")
    with st.container(border=True, key="hero_laboratorio"):
        texto, visual = st.columns([1, 1.15], gap="medium")
        with texto:
            st.caption("EXPERIMENTAÇÃO MATEMÁTICA")
            st.header("A matemática por trás da forma.")
            st.write("Explore sólidos em três dimensões e descubra como somas de Riemann "
                     "aproximam volume, massa e centro de massa.")
            st.markdown("**Comece em três passos**")
            st.markdown("1. Escolha um sólido e o sistema de coordenadas.\n"
                        "2. Defina as dimensões, a densidade e a resolução.\n"
                        "3. Clique em **Calcular** na barra lateral para investigar os resultados.")
            st.caption("Se a barra lateral estiver recolhida, abra-a pelo controle no canto superior esquerdo.")
            st.latex(r"M=\iiint_E \rho(z)\,dV")
        with visual:
            st.subheader("Prévia geométrica · " + NOMES[solido])
            st.caption(SISTEMAS[p.get("sistema", "cartesiano")])
            st.plotly_chart(criar_previa(p), width="stretch", theme=None, key="previa_geometrica",
                            config={"displaylogo": False, "scrollZoom": True})
            st.caption("A forma acompanha as dimensões selecionadas. Nenhuma integração foi realizada ainda.")
            st.latex(DOMINIOS[solido])
    st.subheader("O que você pode investigar")
    for col, titulo, descricao in zip(st.columns(3, gap="medium"),
            ("Geometria e coordenadas", "Densidade e massa", "Precisão numérica"),
            ("Compare cubo, esfera, cilindro e cone em sistemas compatíveis.",
             "Investigue a distribuição de matéria e o deslocamento do centro de massa.",
             "Inspecione células reais e compare o erro ao refinar a discretização.")):
        with col:
            with st.container(border=True):
                st.markdown("**" + titulo + "**")
                st.write(descricao)
    st.caption("O laboratório preserva a distinção entre prévia geométrica, aproximação numérica e referência analítica.")


def renderizar_resumo_celula(celula):
    estado = "Aceito no domínio" if celula["pertence"] else "Rejeitado pelo domínio"
    st.markdown("**" + estado + "**")
    st.caption("Ponto médio (x, y, z), em metros")
    st.write("(" + "; ".join(numero(x, 4) for x in celula["ponto"]) + ")")
    st.metric("Peso de volume (m³)", numero(celula["peso"]))
    st.metric("Contribuição de massa (kg)", numero(celula["contribuicao_massa"]))
    st.caption("Consulte a aba Célula e contribuições para ver Jacobiano, passos, densidade local e momentos.")


def renderizar_convergencia(linhas):
    st.markdown("#### Evolução do erro de volume")
    n = [l["n"] for l in linhas]
    erros = [l["erro_percentual"] for l in linhas]
    fig = go.Figure(go.Scatter(x=n, y=erros, mode="lines+markers", name="Erro relativo",
                             line=dict(color=MINERAL, width=2.5), marker=dict(size=8, symbol="circle"),
                             hovertemplate="n=%{x}<br>Erro=%{y:.6g}%<extra></extra>"))
    fig.update_layout(template="plotly_white", height=290, margin=dict(l=30,r=18,t=12,b=40),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
                      font=dict(color=GRAFITE), showlegend=False,
                      xaxis=dict(title="Subdivisões por direção (n)", tickmode="array", tickvals=n),
                      yaxis=dict(title="Erro relativo (%)", rangemode="tozero", gridcolor=GRADE))
    st.plotly_chart(fig, width="stretch", theme=None, key="grafico_convergencia", config={"displaylogo": False})
    st.write("Erro de volume por resolução: " + "; ".join(f"n={i}: {numero(e)}%" for i,e in zip(n,erros)) + ".")
    st.caption("Os valores completos estão na tabela de refinamento acima. A redução do erro não é necessariamente monotônica.")


def renderizar_sobre():
    with st.container(border=True, key="sobre_projeto"):
        st.caption("PROJETO ACADÊMICO")
        st.header("Sobre o projeto")
        st.write("IntegraSol é um laboratório visual desenvolvido na disciplina de Cálculo III "
                 "do curso de Ciência da Computação da Universidade Federal de Rondônia (UNIR). "
                 "Seu objetivo é aproximar a teoria de integração múltipla da prática computacional, "
                 "permitindo investigar propriedades físicas de sólidos e acompanhar a aproximação numérica.")
        st.markdown("#### Da teoria à experimentação")
        st.write("O núcleo utiliza somas de Riemann pelo método dos pontos médios, com domínios, "
                 "pesos e Jacobianos explícitos. NumPy realiza as operações sobre os arrays, "
                 "Plotly representa a geometria e Streamlit organiza a interação. As fórmulas "
                 "analíticas servem apenas como referência de validação.")
        st.markdown("#### Autores")
        a, b = st.columns(2, gap="medium")
        with a:
            st.markdown("**Ana Julia Santiago Vieira**")
            st.caption("Ciência da Computação · UNIR")
        with b:
            st.markdown("**Cauã Henrique Feitosa de Souza**")
            st.caption("Ciência da Computação · UNIR")
        st.markdown("#### Escopo e transparência")
        st.write("O laboratório trabalha com quatro sólidos analíticos, densidade constante ou linear "
                 "e resoluções de até 40³ amostras. As integrações são aproximações, e a superfície "
                 "visual não substitui os pesos numéricos. Uma experiência complementar compara integrais dupla "
                 "e tripla no paraboloide, com densidade uniforme. Não há importação de modelos externos.")
        st.markdown("[Repositório, documentação e histórico de desenvolvimento](" + REPOSITORIO + ")")


def renderizar_rodape():
    with st.container(key="rodape_integrasol"):
        st.caption("IntegraSol · Cálculo III · Ciência da Computação · UNIR")
        st.markdown("[Código-fonte e documentação no GitHub](" + REPOSITORIO + ")")
