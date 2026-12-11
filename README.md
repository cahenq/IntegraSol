<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/entrega-dark.svg">
  <img src="docs/assets/entrega-light.svg" alt="IntegraSol — Laboratório visual de integração múltipla" width="1280">
</picture>

**Cálculo III · Ciência da Computação · Universidade Federal de Rondônia**

O IntegraSol é um laboratório computacional para investigar como somas de Riemann aproximam volume, massa, primeiros momentos e centro de massa de sólidos. A aplicação relaciona a região de integração, a mudança de coordenadas, o Jacobiano e as contribuições individuais aos resultados numéricos.

[Como executar](docs/guia_execucao.md) · [Guia técnico](docs/guia_tecnico.md) · [Verificação da entrega](docs/verificacao_entrega.md) · [Licença MIT](LICENSE)

## Laboratório

| Geometria | Cartesianas | Cilíndricas | Esféricas |
|---|:---:|:---:|:---:|
| Cubo | Sim | — | — |
| Esfera | Sim | — | Sim |
| Cilindro | Sim | Sim | — |
| Cone | Sim | Sim (radial adaptativa) | — |

- **Laboratório:** prévia geométrica, cálculo explícito, visualização tridimensional, seleção de células, densidade constante ou linear em z e referências analíticas.
- **Como calculou?:** seis etapas do modelo ao refinamento, somas parciais por camadas e comparação de sistemas compatíveis com a mesma configuração física.
- **Integral dupla e tripla:** experiência independente com o paraboloide, comparação de pesos e quantidade de amostras, inspeção de uma coluna e convergência.
- **Sobre o projeto:** finalidade acadêmica, metodologia e autoria.

As imagens da superfície representam a geometria. Os valores calculados são produzidos pelas somas de ponto médio do motor, não por propriedades de uma malha gráfica.

## Início rápido

Requer Python 3.12 e um navegador com suporte a WebGL. Clone ou extraia o repositório e execute os comandos na pasta que contém `app.py`.

**Linux/macOS**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abra <http://localhost:8501>. Após instalar as dependências, a experiência funciona localmente sem APIs externas. Para encerrar, use `Ctrl+C` no terminal. Consulte o [guia de execução](docs/guia_execucao.md) para os demais passos.

## Experimentos de referência

Configuração: R=2 m, H=3 m para cilindro e cone, L=2 m para cubo, densidade uniforme de 1 kg/m³ e n=40. Valores abaixo são exemplos de referência do desenvolvimento; a conferência da execução local é feita pelo script de verificação.

| Sólido | Sistema | Volume aproximado (m³) | Volume analítico (m³) |
|---|---|---:|---:|
| Cubo | Cartesiano | 8,000000 | 8,000000 |
| Esfera | Cartesiano | 33,552000 | 33,510322 |
| Esfera | Esférico | 33,513699 | 33,510322 |
| Cilindro | Cartesiano | 37,920000 | 37,699112 |
| Cilindro | Cilíndrico | 37,699112 | 37,699112 |
| Cone | Cartesiano | 12,609000 | 12,566371 |
| Cone | Cilíndrico | 12,564407 | 12,566371 |

Para a esfera linear com R=2, ρ₀=1000 e a=0,8, o centro analítico é (0; 0; 0,32) m. Para o paraboloide R=2, H=4 e n=20, ambas as somas de volume aproximam 25,164157 m³, com referência 8π m³ e erro de 0,125%.

## Organização do código

```text
app.py                     Controlador e estado de sessão
calculo/
  geometria.py             Limites e pertencimento
  coordenadas.py           Transformações e Jacobianos
  densidade.py             Modelos de distribuição
  integracao.py            Grades, pesos, somas e inspeção
  validacao.py             Referências e refinamento
  didatica.py              Acumulados e comparação de sistemas
  paraboloide.py           Integração dupla e tripla
interface/                 Componentes, cenas, guia e identidade visual
.streamlit/config.toml     Tema da aplicação
scripts/verificar_entrega.py  Verificação reprodutível
tests/                    Testes automatizados
docs/                     Guias e histórico
```

O núcleo `calculo/` não depende de Streamlit ou Plotly. NumPy é utilizado para arrays, transformações e somas explícitas. As referências analíticas são independentes do resultado numérico.

## Testes e evidências

Execute `python -m pytest -q` com o interpretador do ambiente virtual ou use `scripts/verificar_entrega.py` para registrar a saída real da suíte e os resultados numéricos em `docs/evidencias/`. Veja o [procedimento de verificação](docs/verificacao_entrega.md). Os arquivos históricos `docs/execucao-testes.txt` e `docs/resultados_verificados.json` referem-se ao protótipo inicial, não à entrega atual.

## Limites

O laboratório trabalha com geometrias paramétricas predefinidas, n=10, 20 ou 40 na interface, lado/raio de 0,5 a 3 m, altura de 0,5 a 5 m e densidade de referência a partir de 0,001 kg/m³, sem teto físico explícito (sujeita aos limites numéricos). A cena principal desenha até 3.000 pontos médios incluindo a seleção; o motor integra toda a grade. A classificação cartesiana usa o ponto médio sem recortar a fronteira. Pesos curvilíneos são aproximações locais, não volumes exatos de células finitas. O paraboloide estuda volume e centro geométrico homogêneo. Não há CAD/STL, Monte Carlo ou funções arbitrárias.

## Autores

**Ana Julia Santiago Vieira**  
**Cauã Henrique Feitosa de Souza**

Projeto acadêmico de Cálculo III, Ciência da Computação, UNIR. O [registro de atividades](docs/Registros_Desenvolvimento_IntegraSol.docx) preserva o histórico e as ressalvas sobre a reconstrução simulada de datas e encontros. Código sob a [licença MIT](LICENSE).
