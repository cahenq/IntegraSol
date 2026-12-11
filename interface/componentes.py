"""Componentes Streamlit. Recebem resultados; não executam integrações."""

import streamlit as st

NOMES = {"esfera": "Esfera", "cubo": "Cubo", "cilindro": "Cilindro", "cone": "Cone"}
SISTEMAS = {"cartesiano": "Cartesiano (x, y, z)", "cilindrico": "Cilíndrico (r, θ, z)",
            "esferico": "Esférico (s, θ, φ)"}
DOMINIOS = {
    "esfera": r"x^2+y^2+z^2\le R^2",
    "cubo": r"0\le x,y,z\le L",
    "cilindro": r"x^2+y^2\le R^2,\quad 0\le z\le H",
    "cone": r"x^2+y^2\le R^2(1-z/H)^2,\quad 0\le z\le H",
}



def numero(valor, casas=6):
    if valor != 0 and abs(valor) < 10 ** (-casas):
        return f"{valor:.3e}"
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def renderizar_cabecalho():
    from interface.design import renderizar_cabecalho as cabecalho
    cabecalho()




def renderizar_parametros(restaurar):
    with st.sidebar:
        st.caption("INTEGRASOL / LABORATÓRIO")
        st.header("Configurar experiência")
        with st.container(key="config_geometria", border=True):
            st.markdown("#### 01 / Geometria")
            solido = st.selectbox("Sólido", list(NOMES), format_func=NOMES.get,
                                 key="solido")
            opcoes = ["cartesiano"]
            if solido == "esfera":
                opcoes.append("esferico")
            elif solido in ("cilindro", "cone"):
                opcoes.append("cilindrico")
            if st.session_state.get("sistema") not in opcoes:
                st.session_state["sistema"] = "cartesiano"
            sistema = st.selectbox("Sistema de coordenadas", opcoes,
                                   format_func=SISTEMAS.get, key="sistema")
            st.caption("Comprimentos em metros; ângulos em radianos.")
            p = {}
            if solido == "cubo":
                p["lado"] = st.number_input("Lado L (m)", 0.5, 3.0,
                                           step=0.1, key="lado", format="%.2f")
            else:
                p["raio"] = st.number_input("Raio R (m)", 0.5, 3.0,
                                           step=0.1, key="raio", format="%.2f")
                if solido in ("cilindro", "cone"):
                    p["altura"] = st.number_input("Altura H (m)", 0.5, 5.0,
                                                 step=0.1, key="altura", format="%.2f")
        with st.container(key="config_fisica", border=True):
            st.markdown("#### 02 / Propriedades físicas")
            p["densidade"] = st.number_input(
                "Densidade de referência ρ₀ (kg/m³)", min_value=0.001, max_value=None,
                step=0.1, key="densidade", format="%.3f",
                help="Valor positivo em kg/m³. Exemplos: alumínio ≈ 2700; aço ≈ 7850.")
            modelo = st.selectbox("Distribuição de densidade", ["constante", "linear"],
                                  format_func={"constante": "Constante", "linear": "Linear em z"}.get,
                                  key="modelo_densidade")
            if modelo == "linear":
                st.session_state.setdefault("a", 0.0)
                p["modelo_densidade"] = modelo
                p["a"] = st.slider("Coeficiente a", -0.9, 0.9, step=0.1, key="a")
                if solido == "esfera":
                    st.latex(r"\rho(z)=\rho_0(1+az/R)")
                else:
                    st.latex(r"\rho(z)=\rho_0[2+a(z-z_c)/h_z]")
                    st.caption("z_c = metade da altura; h_z = meia altura. Com a = 0, a densidade é 2ρ₀.")
        with st.container(key="config_grade", border=True):
            st.markdown("#### 03 / Discretização")
            p["resolucao"] = st.select_slider("Subdivisões por eixo (n)",
                                               options=[10, 20, 40], key="resolucao")
            st.caption("n³ pontos candidatos na caixa cartesiana." if sistema == "cartesiano"
                       else "n³ pontos médios no domínio paramétrico; todos aceitos.")
        calcular = st.button("Calcular", type="primary", width="stretch",
                             help="Executa a integração com os parâmetros selecionados.")
        st.button("Restaurar exemplo", on_click=restaurar, width="stretch")
        st.caption("Use a seta no topo para recolher os parâmetros e ampliar o laboratório. "
                   "A seta no cabeçalho reabre a barra.")
    if solido != "esfera" or sistema != "cartesiano" or modelo == "linear":
        p["solido"] = solido
    if sistema != "cartesiano":
        p["sistema"] = sistema
    return p, calcular


def renderizar_resultados(resultado, validacao):
    p, g, s = (resultado["parametros"], resultado["grandezas"], resultado["estatisticas"])
    dimensoes = [f"{simbolo} = {numero(p[chave], 2)} m"
                 for chave, simbolo in (("lado", "L"), ("raio", "R"), ("altura", "H"))
                 if chave in p]
    st.caption("Execução exibida: " + " · ".join([
        NOMES[p.get("solido", "esfera")], SISTEMAS[p.get("sistema", "cartesiano")], *dimensoes,
        f"ρ₀ = {numero(p['densidade'], 3)} kg/m³", f"n = {p['resolucao']}"]))
    if p.get("modelo_densidade") == "linear":
        st.caption(f"Densidade linear · a = {numero(p['a'], 2)}")
        grade = resultado["discretizacao"]
        locais = grade["densidades"][grade["mascara"]]
        st.caption(f"Densidade nas amostras aceitas: {numero(float(locais.min()), 3)} a "
                   f"{numero(float(locais.max()), 3)} kg/m³")
    else:
        st.caption("Densidade constante")
    colunas = st.columns(3)
    colunas[0].metric("Volume aproximado (m³)", numero(g["volume"]))
    colunas[1].metric("Massa aproximada (kg)", numero(g["massa"]))
    colunas[2].metric("Erro relativo de volume (%)", numero(100 * validacao["erro_volume_relativo"]))
    centro = "; ".join(numero(x) for x in g["centro_massa"])
    st.write(f"**Centro de massa (m):** ({centro})")
    st.caption(f"{s['candidatos']:,} candidatos · {s['aceitos']:,} aceitos · "
               f"motor: {s['tempo_execucao'] * 1000:.2f} ms (sem renderização)")


def renderizar_indices(n, nomes=None):
    st.subheader("Célula selecionada")
    st.caption(f"Índices de 0 a {n - 1}. A seleção consulta a execução armazenada.")
    if nomes is not None:
        st.caption("Direções paramétricas (i, j, k): " + ", ".join(nomes))
    indices = tuple(int(st.number_input(f"Índice {nome}", min_value=0, max_value=n - 1,
                                       step=1, key=f"indice_{nome}"))
                    for nome in ("i", "j", "k"))
    mostrar = st.checkbox("Mostrar pontos de amostragem", value=True)
    return indices, mostrar


def renderizar_inspetor(celula):
    if "sistema" in celula:
        return renderizar_inspetor_curvilineo(celula)
    st.subheader("Inspeção de uma contribuição")
    estado = "aceito" if celula["pertence"] else "rejeitado"
    st.write(f"**Célula {celula['indices']} · ponto médio {estado}**")
    st.caption("A caixa laranja representa a célula inteira; a fronteira não é recortada.")
    st.latex(DOMINIOS[celula.get("solido", "esfera")])
    linhas = [
        ("Ponto médio (x, y, z)", "; ".join(numero(x) for x in celula["ponto"]), "m"),
        ("Passos (Δx, Δy, Δz)", "; ".join(numero(x) for x in celula["passos"]), "m"),
        ("Jacobiano |J|", numero(celula["jacobiano"]), "1"),
        ("Indicador χE", str(int(celula["pertence"])), "1"),
        ("Elemento da caixa ΔxΔyΔz", numero(celula["dv_caixa"]), "m³"),
        ("Peso w", numero(celula["peso"]), "m³"),
        ("Densidade local ρ(z)", numero(celula["densidade"]), "kg/m³"),
        ("Contribuição Δm = ρ(z)w", numero(celula["contribuicao_massa"]), "kg"),
        ("Parcelas (xΔm, yΔm, zΔm)", "; ".join(numero(x) for x in celula["contribuicoes_momentos"]), "kg·m"),
    ]
    st.dataframe([{"Grandeza": g, "Valor": v, "Unidade": u} for g, v, u in linhas],
                 hide_index=True, width="stretch")
    if not celula["pertence"]:
        st.info("O ponto médio está fora do sólido. Peso e contribuição de massa são nulos.")


def renderizar_explicacao(resultado):
    if "sistema" in resultado["parametros"]:
        return renderizar_explicacao_curvilinea(resultado)
    p, g = resultado["parametros"], resultado["grandezas"]
    with st.expander("Como o computador calculou?", expanded=True):
        st.markdown("**1. Região de integração.** " + NOMES[p.get("solido", "esfera")])
        st.latex(DOMINIOS[p.get("solido", "esfera")])
        st.markdown("**2. Discretização.** O domínio da caixa é subdividido em n intervalos por eixo.")
        st.latex(r"\Delta x=\frac{x_{max}-x_{min}}{n},\quad x_i=x_{min}+(i+\tfrac12)\Delta x")
        st.caption("Passos desta execução (m): " + "; ".join(numero(x) for x in resultado["discretizacao"]["passos"]))
        st.markdown("**3. Contribuição.** O indicador vale 1 dentro do sólido e 0 fora; |J| = 1.")
        st.latex(r"w_{ijk}=\chi_E(x_i,y_j,z_k)\Delta x\Delta y\Delta z,\quad \Delta m=\rho(z_{ijk})w_{ijk}")
        renderizar_lei_densidade(p)
        st.markdown("**4. Soma e centro de massa.**")
        st.latex(r"V_n=\sum_{ijk}w_{ijk},\quad M_n=\sum_{ijk}\Delta m_{ijk}")
        st.latex(r"Q_x=\sum x_i\Delta m,\quad Q_y=\sum y_j\Delta m,\quad Q_z=\sum z_k\Delta m")
        st.latex(r"C_n=(Q_x/M_n,Q_y/M_n,Q_z/M_n)")
        st.write("Primeiros momentos (kg·m): " + "; ".join(numero(q) for q in g["momentos"]))
        st.caption("As referências analíticas são usadas apenas para conferir o resultado.")


def renderizar_validacao(validacao, refinamento):
    st.subheader("Validação e refinamento")
    centro_ref = "; ".join(numero(x) for x in validacao["centro_referencia"])
    st.write(f"Referência independente: **V = {numero(validacao['volume_referencia'], 8)} m³**; "
             f"**M = {numero(validacao['massa_referencia'], 8)} kg**; C = ({centro_ref}) m.")
    st.caption("As referências analíticas são usadas apenas para comparação.")
    st.dataframe([
        {"n": l["n"], "Candidatos": l["candidatos"], "Aceitos": l["aceitos"],
         "Volume (m³)": l["volume"], "Massa (kg)": l["massa"],
         "Vref (m³)": l["referencia_volume"], "Erro absoluto (m³)": l["erro_absoluto"],
         "Erro relativo (%)": l["erro_percentual"]} for l in refinamento
    ], hide_index=True, width="stretch", column_config={
        nome: st.column_config.NumberColumn(format="%.6f") for nome in
        ("Volume (m³)", "Massa (kg)", "Vref (m³)", "Erro absoluto (m³)", "Erro relativo (%)")})
    st.write(f"Erro absoluto da massa: {numero(validacao['erro_massa_absoluto'])} kg. "
             f"Erro relativo: {numero(100 * validacao['erro_massa_relativo'])}%.")
    st.write(f"Erro absoluto do centro ‖Cₙ − Cref‖: {numero(validacao['erro_centro_absoluto'])} m. "
             f"Erro normalizado pela escala geométrica: {numero(validacao['erro_centro_normalizado'])}.")
    st.caption("O erro do centro é a distância até a referência. "
               "O refinamento mantém dimensões e densidade fixas. A fronteira cartesiana pode causar "
               "oscilações no erro; redução monotônica não é uma garantia geral.")



def renderizar_inspetor_curvilineo(celula):
    st.subheader("Inspeção de uma contribuição")
    st.write(f"**Célula {celula['indices']} · ponto médio aceito**")
    st.caption("As arestas laranja representam a transformação dos limites da célula paramétrica. "
               "O peso é aproximado pelo Jacobiano no ponto médio, não pelo volume exato da célula.")
    cone = celula["solido"] == "cone"
    esf = celula["sistema"] == "esferico"
    nomes = "(s, θ, φ)" if esf else "(r, θ, z)"
    unidades = "m; rad; rad" if esf else "m; rad; m"
    nomes_param = "(u, θ, z)" if cone else nomes
    un_param = "1; rad; m" if cone else unidades
    def tripla(valores):
        return "; ".join(numero(x) for x in valores)
    linhas = [
        ("Ponto cartesiano (x, y, z)", tripla(celula["ponto"]), "m; m; m"),
        ("Ponto curvilíneo " + nomes, tripla(celula["ponto_curvilineo"]), unidades),
        ("Ponto paramétrico " + nomes_param, tripla(celula["ponto_parametrico"]), un_param),
        ("Passos " + nomes_param, tripla(celula["passos"]), un_param),
        ("Jacobiano geométrico |J|", numero(celula["jacobiano_geometrico"]), "m²" if esf else "m"),
        ("Jacobiano efetivo |J|", numero(celula["jacobiano"]), "m²" if esf or cone else "m"),
        ("Peso (ΔV aproximado)", numero(celula["peso"]), "m³"),
        ("Densidade local ρ(z)", numero(celula["densidade"]), "kg/m³"),
        ("Contribuição Δm = ρ(z)w", numero(celula["contribuicao_massa"]), "kg"),
        ("Parcelas (xΔm, yΔm, zΔm)", tripla(celula["contribuicoes_momentos"]), "kg·m"),
    ]
    st.dataframe([{"Grandeza": g, "Valor": v, "Unidade": u} for g,v,u in linhas],
                 hide_index=True, width="stretch")
    if cone:
        st.latex(r"r=uR(1-z/H),\qquad |J_{ef}|=rR(1-z/H)")


def renderizar_explicacao_curvilinea(resultado):
    p, g = resultado["parametros"], resultado["grandezas"]
    grade = resultado["discretizacao"]
    with st.expander("Como o computador calculou?", expanded=True):
        st.markdown("**1. Região de integração.** " + NOMES[p["solido"]])
        if p["sistema"] == "esferico":
            st.latex(r"0\le s\le R,\quad 0\le\theta\le2\pi,\quad 0\le\phi\le\pi")
            st.latex(r"x=s\sin\phi\cos\theta,\quad y=s\sin\phi\sin\theta,\quad z=s\cos\phi")
            st.latex(r"dV=s^2\sin\phi\,ds\,d\theta\,d\phi")
        elif p["solido"] == "cone":
            st.latex(r"0\le z\le H,\quad 0\le\theta\le2\pi,\quad 0\le r\le R(1-z/H)")
            st.latex(r"r=uR(1-z/H),\quad 0\le u\le1")
            st.latex(r"dV=uR^2(1-z/H)^2\,du\,d\theta\,dz")
        else:
            st.latex(r"0\le r\le R,\quad 0\le\theta\le2\pi,\quad 0\le z\le H")
            st.latex(r"x=r\cos\theta,\quad y=r\sin\theta,\quad z=z")
            st.latex(r"dV=r\,dr\,d\theta\,dz")
        st.markdown("**2. Discretização.** Pontos médios em cada direção paramétrica.")
        st.write("Passos: " + "; ".join(f"Δ{nome} = {numero(h)}" for nome,h in zip(grade["nomes_parametros"],grade["passos"])))
        st.markdown("**3. Contribuição.** Todos os pontos pertencem ao domínio. "
                    "O Jacobiano efetivo é avaliado em cada ponto médio.")
        st.latex(r"w_{ijk}=|J_{ef}(q_{ijk})|\Delta q_1\Delta q_2\Delta q_3,\quad \Delta m=\rho(z_{ijk})w_{ijk}")
        renderizar_lei_densidade(p)
        st.markdown("**4. Soma e centro de massa.** Os momentos usam coordenadas cartesianas transformadas.")
        st.latex(r"V_n=\sum w_{ijk},\quad M_n=\sum\Delta m,\quad C_n=\frac{\sum (x,y,z)\Delta m}{M_n}")
        st.write("Primeiros momentos (kg·m): " + "; ".join(numero(q) for q in g["momentos"]))
        st.caption("As referências analíticas são usadas somente para comparação.")


def renderizar_lei_densidade(p):
    if p.get("modelo_densidade") != "linear":
        st.latex(r"\rho(z)=\rho_0")
    elif p.get("solido", "esfera") == "esfera":
        st.latex(r"\rho(z)=\rho_0(1+az/R)")
    else:
        st.latex(r"\rho(z)=\rho_0[2+a(z-z_c)/h_z]")
    st.caption("A densidade é avaliada no ponto médio cartesiano de cada célula.")
