<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/hero-dark.svg">
  <img src="docs/assets/editorial/hero-light.svg" alt="IntegraSol — Laboratório visual de integração múltipla · Cálculo III · UNIR" width="1280">
</picture>
<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/tag-python-dark.svg">
  <img src="docs/assets/editorial/tag-python-light.svg" alt="Python 3.12" width="142">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/tag-numpy-dark.svg">
  <img src="docs/assets/editorial/tag-numpy-light.svg" alt="NumPy" width="142">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/tag-streamlit-dark.svg">
  <img src="docs/assets/editorial/tag-streamlit-light.svg" alt="Streamlit" width="142">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/tag-plotly-dark.svg">
  <img src="docs/assets/editorial/tag-plotly-light.svg" alt="Plotly" width="142">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/tag-mit-dark.svg">
  <img src="docs/assets/editorial/tag-mit-light.svg" alt="Licença MIT" width="142">
</picture>
</p>
<p align="center">
<a href="#laboratorio"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/nav-laboratorio-dark.svg">
  <img src="docs/assets/editorial/nav-laboratorio-light.svg" alt="O laboratório" width="148">
</picture></a>
<a href="#experimentos"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/nav-experimentos-dark.svg">
  <img src="docs/assets/editorial/nav-experimentos-light.svg" alt="Experimentos numéricos" width="148">
</picture></a>
<a href="#execucao"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/nav-execucao-dark.svg">
  <img src="docs/assets/editorial/nav-execucao-light.svg" alt="Comece a explorar" width="148">
</picture></a>
<a href="#arquitetura"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/nav-arquitetura-dark.svg">
  <img src="docs/assets/editorial/nav-arquitetura-light.svg" alt="Organização do código" width="148">
</picture></a>
<a href="#evolucao"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/nav-evolucao-dark.svg">
  <img src="docs/assets/editorial/nav-evolucao-light.svg" alt="Evolução e perspectivas" width="148">
</picture></a>
</p>
O **IntegraSol** é um laboratório computacional para investigar como pequenas contribuições de volume se transformam em uma aproximação de uma integral. A aplicação relaciona geometria, mudança de coordenadas, Jacobianos e densidade às propriedades físicas de sólidos.

Desenvolvido na disciplina de Cálculo III do curso de Ciência da Computação da Universidade Federal de Rondônia (UNIR).
<a id="laboratorio"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-01-dark.svg">
  <img src="docs/assets/editorial/sec-01-light.svg" alt="O laboratório" width="960">
</picture>
</h2>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/solidos-dark.svg">
  <img src="docs/assets/editorial/solidos-light.svg" alt="Quatro modelos do laboratório: cubo, esfera, cilindro e cone. Ilustração esquemática." width="960">
</picture>
| Sólido | Cartesianas | Cilíndricas | Esféricas |
|---|:---:|:---:|:---:|
| Cubo | Sim | — | — |
| Esfera | Sim | — | Sim |
| Cilindro | Sim | Sim | — |
| Cone | Sim | Sim (radial adaptativa) | — |

**Laboratório.** Prévia geométrica, volume, massa, primeiros momentos, centro de massa, densidade constante ou linear em z e inspeção de células reais.

**Como calculou?** Seis etapas de estudo, do domínio à soma acumulada e ao refinamento, com comparação entre sistemas compatíveis.

**Integral dupla e tripla.** Uma experiência independente com o paraboloide, que relaciona contribuições de área e altura às células tridimensionais.

**Sobre o projeto.** Finalidade acadêmica, metodologia e autoria.
<a id="metodo"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-02-dark.svg">
  <img src="docs/assets/editorial/sec-02-light.svg" alt="Da região ao resultado" width="960">
</picture>
</h2>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/fluxo-dark.svg">
  <img src="docs/assets/editorial/fluxo-light.svg" alt="Fluxo: domínio, grade, Jacobiano, peso, soma e validação." width="960">
</picture>
O método dos pontos médios é implementado em Python e NumPy. Cada ponto recebe um peso de volume calculado a partir dos passos, do Jacobiano e, quando necessário, do indicador de pertencimento à região.

| Sistema | Jacobiano | Elemento aproximado |
|---|---|---|
| Cartesiano | 1 | χE Δx Δy Δz |
| Cilíndrico | r | r Δr Δθ Δz |
| Esférico | s² sen φ | s² sen φ Δs Δθ Δφ |

No cone, a transformação radial adaptativa introduz o fator adicional de mudança de variável. A densidade é avaliada na posição de cada amostra; a massa e os primeiros momentos são somados separadamente do volume.

A superfície gráfica é uma representação do domínio, não o mecanismo de cálculo do volume. Consulte o [guia técnico](docs/guia_tecnico.md) para as expressões completas.
<a id="experimentos"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-03-dark.svg">
  <img src="docs/assets/editorial/sec-03-light.svg" alt="Experimentos numéricos" width="960">
</picture>
</h2>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/convergencia-dark.svg">
  <img src="docs/assets/editorial/convergencia-light.svg" alt="Esfera R=2 m: erro cartesiano de 5,424234%, 0,840572%, 0,124375%; erro esférico de 0,161389%, 0,040318%, 0,010078% para n=10,20,40." width="960">
</picture>
Para n=40, densidade uniforme de 1 kg/m³, R=2 m, H=3 m e L=2 m, os experimentos de referência são:

| Sólido | Sistema | Volume numérico (m³) | Referência (m³) |
|---|---|---:|---:|
| Cubo | Cartesiano | 8,000000 | 8,000000 |
| Esfera | Cartesiano | 33,552000 | 33,510322 |
| Esfera | Esférico | 33,513699 | 33,510322 |
| Cilindro | Cartesiano | 37,920000 | 37,699112 |
| Cilindro | Cilíndrico | 37,699112 | 37,699112 |
| Cone | Cartesiano | 12,609000 | 12,566371 |
| Cone | Cilíndrico | 12,564407 | 12,566371 |

Para uma esfera de raio 2 m com densidade linear, ρ₀=1000 kg/m³ e a=0,8, a referência do centro de massa é z=0,32 m. No paraboloide com R=2 m, H=4 m e n=20, as integrais dupla e tripla aproximam 25,164157 m³ (referência 8π m³; erro de 0,125%).

Os dados de referência podem ser reproduzidos pelo motor. A redução do erro depende da geometria e do sistema; na integração cartesiana, não é necessariamente monotônica.
<a id="execucao"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-04-dark.svg">
  <img src="docs/assets/editorial/sec-04-light.svg" alt="Comece a explorar" width="960">
</picture>
</h2>

Requer Python 3.12 e navegador com suporte a WebGL. Clone ou extraia o repositório e abra um terminal na pasta de `app.py`.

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

Abra <http://localhost:8501>. A aplicação funciona localmente após a instalação das dependências. Para encerrar, pressione `Ctrl+C`.

[Guia de execução](docs/guia_execucao.md) · [Guia técnico](docs/guia_tecnico.md)
<a id="arquitetura"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-05-dark.svg">
  <img src="docs/assets/editorial/sec-05-light.svg" alt="Organização do código" width="960">
</picture>
</h2>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/arquitetura-dark.svg">
  <img src="docs/assets/editorial/arquitetura-light.svg" alt="Arquitetura: app.py coordena os módulos de cálculo e interface; testes e documentação dão suporte." width="960">
</picture>
| Camada | Responsabilidade |
|---|---|
| [`calculo/`](calculo/) | Geometria, coordenadas, densidade, integração, validação, didática e paraboloide |
| [`interface/`](interface/) | Componentes, cenas Plotly, modo guiado e identidade visual |
| [`app.py`](app.py) | Coordenação e estado da sessão |
| [`tests/`](tests/) | Testes matemáticos e funcionais |
| [`docs/`](docs/) | Guias, resultados e histórico |

O núcleo de cálculo funciona sem Streamlit e Plotly. As referências analíticas são independentes da aproximação numérica.

Para reproduzir os testes, execute `python -m pytest -q` com o Python do ambiente virtual. O módulo `scripts/verificar_entrega.py`, quando presente, registra a saída e os experimentos numéricos em `docs/evidencias/`. Os registros antigos em `docs/` correspondem à fase inicial do projeto.
<a id="evolucao"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-06-dark.svg">
  <img src="docs/assets/editorial/sec-06-light.svg" alt="Evolução e perspectivas" width="960">
</picture>
</h2>

O projeto evoluiu da esfera cartesiana para um laboratório com quatro sólidos, três sistemas de coordenadas, densidade variável, inspeção numérica, soma por camadas e uma experiência com o paraboloide.

A resolução na interface é de 10, 20 ou 40 subdivisões por direção. Os modelos são paramétricos; a fronteira cartesiana é classificada pelo ponto médio e a cena principal desenha até 3.000 pontos, sem reduzir a grade usada no cálculo.

Como continuidade, destacam-se o refinamento adaptativo, novos modelos de densidade, ampliação das geometrias, exportação de experimentos e comparação com outros métodos numéricos. Essas possibilidades ainda não fazem parte da aplicação.

[Leia mais sobre a evolução e as perspectivas](docs/evolucao.md).
<a id="autores"></a>
<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/sec-07-dark.svg">
  <img src="docs/assets/editorial/sec-07-light.svg" alt="Autores e licença" width="960">
</picture>
</h2>

**Ana Julia Santiago Vieira**  
**Cauã Henrique Feitosa de Souza**

Projeto acadêmico de Cálculo III · Ciência da Computação · Universidade Federal de Rondônia.

[Registro de atividades](docs/Registros_Desenvolvimento_IntegraSol.docx) (histórico com as ressalvas originais) · [Licença MIT](LICENSE)
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/editorial/rodape-dark.svg">
  <img src="docs/assets/editorial/rodape-light.svg" alt="IntegraSol · Universidade Federal de Rondônia" width="960">
</picture>
