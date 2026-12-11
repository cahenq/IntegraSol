# Evolução e perspectivas

O IntegraSol surgiu como uma experiência de integração cartesiana de uma esfera. A partir desse núcleo, o laboratório passou a representar outros sólidos e a explorar a influência do sistema de coordenadas, da densidade e da discretização sobre os resultados.

## Desenvolvimento

| Frente | Resultado incorporado |
|---|---|
| Geometria | Cubo, esfera, cilindro e cone com domínios paramétricos |
| Integração | Somas de Riemann em coordenadas cartesianas, cilíndricas e esféricas, nas combinações compatíveis |
| Propriedades físicas | Volume, massa, primeiros momentos e centro de massa; densidade constante e linear em z |
| Visualização | Prévia geométrica, amostras reais, inspeção de células e representação de Jacobianos |
| Recursos didáticos | Seis etapas de estudo, soma acumulada por camadas e comparação de sistemas |
| Integrais dupla e tripla | Comparação das duas somas de volume em uma região sob um paraboloide |
| Interface | Tema próprio, barra lateral retrátil, navegação e seção de autoria |

## Limitações atuais

O laboratório trabalha com modelos paramétricos predefinidos, resolução máxima de 40 subdivisões por direção na interface e densidade linear dependente de z. A classificação cartesiana é feita pelo ponto médio, sem recortar exatamente as células de fronteira. Nas coordenadas curvilíneas, os pesos são aproximações locais do elemento de volume. A cena representa apenas uma amostra dos pontos integrados.

A experiência do paraboloide utiliza densidade uniforme e se concentra em volume e centro geométrico. A convergência cartesiana pode não ser monotônica. O custo de memória e processamento da grade tridimensional cresce com n³.

## Perspectivas

- Ampliação das regiões paramétricas, incluindo elipsoides e outras superfícies de revolução.
- Novos perfis de densidade espacial com validação de positividade e referências independentes.
- Comparação com quadraturas de ordem superior e Monte Carlo, com análise do custo e do erro.
- Refinamento adaptativo de células próximas a fronteiras curvas.
- Exportação de dados, gráficos e registros de experimentos para atividades acadêmicas.
- Estudos de acessibilidade e usabilidade com estudantes e professores.
- Investigação de malhas externas, condicionada à validação geométrica e numérica.

Essas possibilidades são extensões de pesquisa e desenvolvimento, não funcionalidades disponíveis na aplicação atual.

[Guia técnico](guia_tecnico.md) · [Guia de execução](guia_execucao.md) · [Registro de atividades](Registros_Desenvolvimento_IntegraSol.docx)
