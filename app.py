"""Coordena o laboratório, o estado da execução e a apresentação."""

import streamlit as st

from calculo import integracao, validacao
from interface import componentes as ui
from interface import design, guiado, paraboloide
from interface.visualizacao import criar_visualizacao_solido


def restaurar_exemplo():
    st.session_state.update(solido="esfera", sistema="cartesiano", lado=2.0, altura=3.0,
                            raio=2.0, densidade=1.0, resolucao=40,
                            modelo_densidade="constante", a=0.0,
                            resultado=None, validacao=None, refinamento=None,
                            indice_i=20, indice_j=20, indice_k=20,
                            calcular_exemplo=True)


def renderizar_laboratorio(parametros):
    resultado = st.session_state.resultado
    if resultado is None:
        design.renderizar_inicio(parametros)
        return

    if parametros != resultado["parametros"]:
        st.warning("Parâmetros alterados. Clique em Calcular para atualizar. "
                   "Os resultados, a cena e o inspetor ainda pertencem à execução indicada abaixo.")
    else:
        st.caption("Resultado atualizado para os parâmetros selecionados.")

    with st.container(border=True, key="resultado_resumo"):
        st.subheader("Resultados da integração")
        ui.renderizar_resultados(resultado, st.session_state.validacao)

    n = resultado["parametros"]["resolucao"]
    for eixo in ("i", "j", "k"):
        chave = f"indice_{eixo}"
        if chave not in st.session_state or st.session_state[chave] >= n:
            st.session_state[chave] = n // 2

    cena, controles = st.columns([2.8, 1], gap="small")
    with controles:
        with st.container(border=True, key="painel_celula"):
            indices, mostrar = ui.renderizar_indices(
                n, resultado["discretizacao"].get("nomes_parametros"))
            celula = integracao.inspecionar_celula(resultado, *indices)
            design.renderizar_resumo_celula(celula)
    with cena:
        with st.container(border=True, key="painel_cena"):
            st.subheader("Visualização espacial")
            figura, desenhados = criar_visualizacao_solido(resultado, celula, mostrar)
            design.estilizar_cena(figura)
            st.plotly_chart(figura, width="stretch", theme=None, key="cena",
                            config={"displaylogo": False, "scrollZoom": True})
            st.caption(f"{desenhados} pontos médios desenhados, incluindo a célula selecionada. "
                       "A soma utiliza todos os candidatos. Arraste para girar; use a roda para aproximar. "
                       "Recolha a barra lateral para ampliar a área de trabalho.")
            st.caption("Alternativa à cena: use os índices i, j e k e consulte a tabela de contribuições.")

    detalhes, metodo, conferencia = st.tabs([
        "Célula e contribuições", "Método de cálculo", "Validação e refinamento"
    ])
    with detalhes:
        ui.renderizar_inspetor(celula)
    with metodo:
        ui.renderizar_explicacao(resultado)
    with conferencia:
        ui.renderizar_validacao(st.session_state.validacao, st.session_state.refinamento)
        design.renderizar_convergencia(st.session_state.refinamento)


def main():
    st.set_page_config(page_title="IntegraSol | Laboratório de integração", layout="wide",
                       initial_sidebar_state="expanded", page_icon=str(design.FAVICON))
    for chave, valor in {"solido": "esfera", "sistema": "cartesiano", "lado": 2.0, "altura": 3.0,
                         "raio": 2.0, "densidade": 1.0, "resolucao": 40,
                         "modelo_densidade": "constante", "a": 0.0,
                         "resultado": None, "calcular_exemplo": False}.items():
        st.session_state.setdefault(chave, valor)
    design.renderizar_cabecalho()
    parametros, calcular = ui.renderizar_parametros(restaurar_exemplo)
    calcular = st.session_state.pop("calcular_exemplo", False) or calcular
    if calcular:
        try:
            with st.spinner("Calculando as somas de Riemann e conferindo referências…"):
                if "sistema" in parametros:
                    resultado = integracao.integrar_curvilineo(**parametros)
                elif "solido" in parametros:
                    resultado = integracao.integrar_cartesiano(**parametros)
                else:
                    resultado = integracao.integrar_esfera(**parametros)
                conferencia = validacao.validar_resultado(resultado)
                refinamento = validacao.estudo_refinamento_cartesiano(resultado)
            st.session_state.update(resultado=resultado, validacao=conferencia,
                                    refinamento=refinamento, comparacao_guiada=None, percentual_guiado=0)
        except ValueError as erro:
            st.error(str(erro))
    laboratorio, guia, integrais, sobre = st.tabs(["Laboratório", "Como calculou?", "Integral dupla e tripla", "Sobre o projeto"])
    with laboratorio:
        renderizar_laboratorio(parametros)
    with guia:
        guiado.renderizar(st.session_state.resultado, st.session_state.get("validacao"),
                           st.session_state.get("refinamento"), parametros)
    with integrais:
        paraboloide.renderizar()
    with sobre:
        design.renderizar_sobre()
    design.renderizar_rodape()


if __name__ == "__main__":
    main()
