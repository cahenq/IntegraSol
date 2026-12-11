"""Componentes Streamlit. Recebem resultados; não executam integrações."""

import streamlit as st

NOMES = {"esfera": "Esfera", "cubo": "Cubo", "cilindro": "Cilindro", "cone": "Cone"}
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
    st.title("IntegraSol")
    st.write("Laboratório visual de integração múltipla.")




def renderizar_parametros(restaurar):
    with st.sidebar:
        st.header("Parâmetros")

        solido = st.selectbox(
            "Sólido",
            list(NOMES),
            format_func=NOMES.get,
            key="solido",
        )

        st.caption("Coordenadas cartesianas · Comprimentos em metros")

        p = {}

        if solido == "cubo":
            p["lado"] = st.number_input(
                "Lado L (m)",
                min_value=0.5,
                max_value=3.0,
                step=0.1,
                key="lado",
                format="%.2f",
            )

        else:
            p["raio"] = st.number_input(
                "Raio R (m)",
                min_value=0.5,
                max_value=3.0,
                step=0.1,
                key="raio",
                format="%.2f",
            )

            if solido in ("cilindro", "cone"):
                p["altura"] = st.number_input(
                    "Altura H (m)",
                    min_value=0.5,
                    max_value=5.0,
                    step=0.1,
                    key="altura",
                    format="%.2f",
                )

        p["densidade"] = st.number_input(
            "Densidade ρ₀ (kg/m³)",
            min_value=0.001,
            max_value=None,
            step=0.1,
            key="densidade",
            format="%.3f",
            help=(
                "Densidade do material em kg/m³. "
                "Informe um valor positivo. "
                "Exemplos: alumínio ≈ 2700; aço ≈ 7850."
            ),
        )

        p["resolucao"] = st.select_slider(
            "Subdivisões por eixo (n)",
            options=[10, 20, 40],
            key="resolucao",
        )

        st.caption(
            "n³ pontos candidatos na caixa cartesiana do sólido."
        )

        calcular = st.button(
            "Calcular",
            type="primary",
            width="stretch",
        )

        st.button(
            "Restaurar exemplo",
            on_click=restaurar,
            width="stretch",
        )

    # O formato legado da esfera mantém a compatibilidade com os testes.
    if solido != "esfera":
        p["solido"] = solido

    return p, calcular

    with st.sidebar:
        st.header("Parâmetros")
        solido = st.selectbox("Sólido", list(NOMES), format_func=NOMES.get,
                             key="solido")
        st.caption("Coordenadas cartesianas · Comprimentos em metros")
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
        p["densidade"] = st.number_input("Densidade ρ₀ (kg/m³)", 0.5, 3.0,
                                       step=0.1, key="densidade", format="%.2f")
        p["resolucao"] = st.select_slider("Subdivisões por eixo (n)",
                                           options=[10, 20, 40], key="resolucao")
        st.caption("n³ pontos candidatos na caixa cartesiana do sólido.")
        calcular = st.button("Calcular", type="primary", width="stretch")
        st.button("Restaurar exemplo", on_click=restaurar, width="stretch")
    # O formato legado da esfera mantém a compatibilidade com os testes.
    if solido != "esfera":
        p["solido"] = solido
    return p, calcular


def renderizar_resultados(resultado, validacao):
    p, g, s = (resultado["parametros"], resultado["grandezas"], resultado["estatisticas"])
    dimensoes = [f"{simbolo} = {numero(p[chave], 2)} m"
                 for chave, simbolo in (("lado", "L"), ("raio", "R"), ("altura", "H"))
                 if chave in p]
    st.caption("Execução exibida: " + " · ".join([
        NOMES[p.get("solido", "esfera")], *dimensoes,
        f"ρ₀ = {numero(p['densidade'], 2)} kg/m³", f"n = {p['resolucao']}"]))
    colunas = st.columns(3)
    colunas[0].metric("Volume aproximado (m³)", numero(g["volume"]))
    colunas[1].metric("Massa aproximada (kg)", numero(g["massa"]))
    colunas[2].metric("Erro relativo de volume (%)", numero(100 * validacao["erro_volume_relativo"]))
    centro = "; ".join(numero(x) for x in g["centro_massa"])
    st.write(f"**Centro de massa (m):** ({centro})")
    st.caption(f"{s['candidatos']:,} candidatos · {s['aceitos']:,} aceitos · "
               f"motor: {s['tempo_execucao'] * 1000:.2f} ms (sem renderização)")


def renderizar_indices(n):
    st.subheader("Região e célula selecionada")
    st.caption(f"Índices de 0 a {n - 1}. A seleção consulta a execução armazenada.")
    colunas = st.columns(3)
    indices = tuple(int(col.number_input(nome, min_value=0, max_value=n - 1,
                                        step=1, key=f"indice_{nome}"))
                    for col, nome in zip(colunas, ("i", "j", "k")))
    mostrar = st.checkbox("Mostrar pontos de amostragem", value=True)
    return indices, mostrar


def renderizar_inspetor(celula):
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
        ("Densidade ρ₀", numero(celula["densidade"]), "kg/m³"),
        ("Contribuição Δm = ρ₀w", numero(celula["contribuicao_massa"]), "kg"),
        ("Parcelas (xΔm, yΔm, zΔm)", "; ".join(numero(x) for x in celula["contribuicoes_momentos"]), "kg·m"),
    ]
    st.dataframe([{"Grandeza": g, "Valor": v, "Unidade": u} for g, v, u in linhas],
                 hide_index=True, width="stretch")
    if not celula["pertence"]:
        st.info("O ponto médio está fora do sólido. Peso e contribuição de massa são nulos.")


def renderizar_explicacao(resultado):
    p, g = resultado["parametros"], resultado["grandezas"]
    with st.expander("Como o computador calculou?", expanded=False):
        st.markdown("**1. Região de integração.** " + NOMES[p.get("solido", "esfera")])
        st.latex(DOMINIOS[p.get("solido", "esfera")])
        st.markdown("**2. Discretização.** O domínio da caixa é subdividido em n intervalos por eixo.")
        st.latex(r"\Delta x=\frac{x_{max}-x_{min}}{n},\quad x_i=x_{min}+(i+\tfrac12)\Delta x")
        st.caption("Passos desta execução (m): " + "; ".join(numero(x) for x in resultado["discretizacao"]["passos"]))
        st.markdown("**3. Contribuição.** O indicador vale 1 dentro do sólido e 0 fora; |J| = 1.")
        st.latex(r"w_{ijk}=\chi_E(x_i,y_j,z_k)\Delta x\Delta y\Delta z,\quad \Delta m=\rho_0w_{ijk}")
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
