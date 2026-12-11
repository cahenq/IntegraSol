"""Seis etapas do modo guiado, usando a execução armazenada."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from calculo import didatica, integracao
from interface import design, componentes as ui
from interface.visualizacao import criar_pontos_amostragem, criar_visualizacao_solido

ETAPAS = ("1 · Modelo", "2 · Integral", "3 · Divisão", "4 · Contribuição", "5 · Soma", "6 · Refinamento")


def mover(delta):
    i = ETAPAS.index(st.session_state.get("etapa_guiada", ETAPAS[0]))
    st.session_state["etapa_guiada"] = ETAPAS[max(0, min(len(ETAPAS)-1, i+delta))]


def integral(p):
    s = p.get("sistema", "cartesiano")
    sol = p.get("solido", "esfera")
    if s == "esferico":
        st.latex(r"V=\int_0^R\int_0^{2\pi}\int_0^\pi s^2\sin\phi\,d\phi\,d\theta\,ds")
        st.latex(r"x=s\sin\phi\cos\theta,\quad y=s\sin\phi\sin\theta,\quad z=s\cos\phi")
        st.latex(r"|J|=s^2\sin\phi")
    elif s == "cilindrico" and sol == "cone":
        st.latex(r"V=\int_0^H\int_0^{2\pi}\int_0^{R(1-z/H)}r\,dr\,d\theta\,dz")
        st.latex(r"x=r\cos\theta,\quad y=r\sin\theta,\quad r=uR(1-z/H)")
        st.latex(r"|J_{ef}|=uR^2(1-z/H)^2")
        st.caption("O motor subdivide u entre 0 e 1, adaptando o raio à altura.")
    elif s == "cilindrico":
        st.latex(r"V=\int_0^H\int_0^{2\pi}\int_0^Rr\,dr\,d\theta\,dz")
        st.latex(r"x=r\cos\theta,\quad y=r\sin\theta,\quad |J|=r")
    else:
        st.latex(r"V=\iiint_B\chi_E(x,y,z)\,dx\,dy\,dz,\qquad |J|=1")
        st.latex(ui.DOMINIOS[sol])
        st.caption("B é a caixa que contém o sólido; χE vale 1 dentro da região e 0 fora.")
    st.latex(r"M=\iiint_E\rho(z)\,dV,\qquad C=\frac{1}{M}\iiint_E(x,y,z)\rho(z)\,dV")
    ui.renderizar_lei_densidade(p)


def cena_parcial(resultado, camadas):
    fig = design.criar_previa(resultado["parametros"])
    ids = didatica.indices_parciais(resultado, camadas)
    if len(ids):
        fig.add_trace(criar_pontos_amostragem(resultado, ids))
    fig.update_layout(height=430, showlegend=False)
    return fig, len(ids)


def selecao_celula(resultado):
    n = resultado["parametros"]["resolucao"]
    indices = tuple(min(n-1, max(0, int(st.session_state.get("indice_"+e, n//2)))) for e in "ijk")
    return integracao.inspecionar_celula(resultado, *indices)


def renderizar_soma(resultado):
    n = resultado["parametros"]["resolucao"]
    dados = didatica.acumulados_por_camada(resultado)
    st.write("As camadas são incluídas em ordem crescente de **" + dados["eixo"] + "**. "
             "Os acumulados são somas dos pesos e das massas reais, não frações interpoladas do resultado final.")
    pct = st.select_slider("Camadas incluídas (%)", options=[0, 25, 50, 75, 100], key="percentual_guiado")
    k = round(n*pct/100)
    st.progress(k/n, text=f"{k} de {n} camadas · {k*n*n:,} candidatos processados")
    a,b,c = st.columns(3)
    a.metric("Volume acumulado (m³)", ui.numero(dados["volume"][k]))
    b.metric("Massa acumulada (kg)", ui.numero(dados["massa"][k]))
    c.metric("Amostras aceitas", f"{int(dados['aceitos'][k]):,}")
    fig, desenhados = cena_parcial(resultado, k)
    st.plotly_chart(fig, width="stretch", theme=None, key="soma_guiada_cena", config={"displaylogo":False})
    st.caption(f"{desenhados} pontos aceitos desenhados (até 3.000). A superfície é apenas referência; o cálculo inclui todas as amostras das camadas escolhidas.")
    ks = np.arange(n+1)
    fig = go.Figure(go.Scatter(x=ks, y=dados["volume"], mode="lines+markers", name="Volume acumulado", line=dict(color=design.MINERAL)))
    fig.add_vline(x=k, line_color=design.COBRE, line_dash="dash")
    fig.update_layout(template="plotly_white", height=300, margin=dict(l=30,r=15,t=15,b=35), xaxis_title="Camadas", yaxis_title="Volume acumulado (m³)")
    st.plotly_chart(fig, width="stretch", key="soma_guiada_grafico", config={"displaylogo":False})
    st.dataframe([{"Camadas": j, "Volume acumulado (m³)": float(dados["volume"][j]), "Massa acumulada (kg)": float(dados["massa"][j])} for j in sorted(set([0,round(n/4),round(n/2),round(3*n/4),n,k]))], hide_index=True, width="stretch")
    if k == n:
        st.caption("A soma completa coincide com a integração armazenada, salvo arredondamento de ponto flutuante.")


def renderizar(resultado, conferencia, refinamento, parametros):
    st.header("Como o computador calculou?")
    if resultado is None:
        st.write("Realize uma integração no Laboratório para começar a investigação. A sequência utilizará as contribuições reais dessa execução.")
        return
    p = resultado["parametros"]
    st.caption("Execução estudada: " + ui.NOMES[p.get("solido", "esfera")] + " · " + ui.SISTEMAS[p.get("sistema", "cartesiano")] + f" · n = {p['resolucao']}")
    if parametros != p:
        st.caption("Os parâmetros da barra lateral mudaram; este guia ainda utiliza a última integração concluída.")
    etapa = st.radio("Etapa do estudo", ETAPAS, horizontal=True, key="etapa_guiada")
    i = ETAPAS.index(etapa)
    st.progress((i+1)/len(ETAPAS), text=f"Etapa {i+1} de {len(ETAPAS)}")
    with st.container(border=True, key="conteudo_guiado"):
        if i == 0:
            st.subheader("Modelo e região de integração")
            st.write("O sólido contínuo é definido por uma região matemática antes de ser discretizado.")
            st.latex(ui.DOMINIOS[p.get("solido", "esfera")])
            st.write(" · ".join(f"{nome} = {ui.numero(p[chave], 3)} m" for chave,nome in (("raio","R"),("altura","H"),("lado","L")) if chave in p))
            ui.renderizar_lei_densidade(p)
            if st.checkbox("Exibir superfície de referência", key="modelo_guiado_previa"):
                st.plotly_chart(design.criar_previa(p), width="stretch", theme=None, key="modelo_guiado_cena", config={"displaylogo":False})
            else:
                st.caption("Exiba a superfície aqui ou consulte a cena na aba Laboratório.")
        elif i == 1:
            st.subheader("Integral e mudança de variáveis")
            integral(p)
        elif i == 2:
            st.subheader("Discretização do domínio")
            g = resultado["discretizacao"]
            nomes = g.get("nomes_parametros", ("x","y","z"))
            st.latex(r"q_i=q_{min}+(i+\tfrac12)\Delta q,\qquad \Delta q=(q_{max}-q_{min})/n")
            st.dataframe([{"Direção": nome, "Limite inferior": lo, "Limite superior": hi, "Passo": h} for nome,(lo,hi),h in zip(nomes,g["limites"],g["passos"])], hide_index=True, width="stretch")
            st.write(f"{resultado['estatisticas']['candidatos']:,} candidatos; {resultado['estatisticas']['aceitos']:,} aceitos.")
            celula = selecao_celula(resultado)
            fig, total = criar_visualizacao_solido(resultado, celula, True)
            design.estilizar_cena(fig)
            st.plotly_chart(fig, width="stretch", key="divisao_guiada", theme=None, config={"displaylogo":False})
            st.caption(f"{total} pontos representados. Os índices da aba Laboratório controlam a célula selecionada.")
        elif i == 3:
            st.subheader("Uma contribuição real")
            celula = selecao_celula(resultado)
            ui.renderizar_inspetor(celula)
            st.latex(r"\Delta m=\rho(z)w")
            st.write(f"{ui.numero(celula['densidade'])} × {ui.numero(celula['peso'])} ≈ {ui.numero(celula['contribuicao_massa'])} kg")
            if "sistema" in p:
                _,j,k = celula["indices"]
                n = p["resolucao"]
                c1,c2 = [integracao.inspecionar_celula(resultado, a,j,k) for a in (0,n-1)]
                st.markdown("#### Por que o Jacobiano importa?")
                st.caption("Duas células com os mesmos passos paramétricos e ângulos/altura fixos, variando apenas a direção radial.")
                st.dataframe([{"Índices": str(c["indices"]), "Raio (m)": c["ponto_curvilineo"][0], "Jacobiano efetivo": c["jacobiano"], "Peso (m³)": c["peso"]} for c in (c1,c2)], hide_index=True, width="stretch")
        elif i == 4:
            st.subheader("Soma acumulada")
            renderizar_soma(resultado)
        else:
            st.subheader("Refinamento e comparação")
            ui.renderizar_validacao(conferencia, refinamento)
            ns = [l["n"] for l in refinamento]
            fig = go.Figure(go.Scatter(x=ns, y=[l["erro_percentual"] for l in refinamento], mode="lines+markers", line=dict(color=design.MINERAL), name="Erro de volume"))
            fig.update_layout(template="plotly_white", height=290, margin=dict(l=35,r=15,t=12,b=40), xaxis=dict(title="Resolução (n)",tickmode="array",tickvals=ns), yaxis=dict(title="Erro relativo (%)",rangemode="tozero"))
            st.plotly_chart(fig, width="stretch", theme=None, key="refinamento_guiado", config={"displaylogo":False})
            st.markdown("#### Comparar sistemas de coordenadas")
            st.caption("A comparação conserva as dimensões, a densidade e a resolução. Só o sistema de coordenadas muda.")
            if p.get("solido", "esfera") == "cubo":
                st.write("O cubo utiliza apenas coordenadas cartesianas neste laboratório.")
            elif st.button("Comparar sistemas", key="comparar_guiado"):
                st.session_state["comparacao_guiada"] = (dict(p), didatica.comparar_sistemas(resultado))
            cache = st.session_state.get("comparacao_guiada")
            if cache and cache[0] == p:
                st.dataframe([{"Sistema": ui.SISTEMAS[l["sistema"]], "Volume (m³)": l["volume"], "Massa (kg)": l["massa"], "Erro V (%)": l["erro_volume"], "Erro M (%)": l["erro_massa"], "Erro CM (m)": l["erro_centro"], "Aceitos": l["aceitos"], "Candidatos": l["candidatos"]} for l in cache[1]], hide_index=True, width="stretch")
    anterior, _, proximo = st.columns([1,2,1])
    anterior.button("Anterior", key="guiado_anterior", on_click=mover, args=(-1,), disabled=i==0, width="stretch")
    proximo.button("Próximo", key="guiado_proximo", on_click=mover, args=(1,), disabled=i==5, width="stretch")
