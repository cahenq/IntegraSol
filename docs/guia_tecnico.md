# Guia técnico

## 1. Regiões e coordenadas

O método implementa somas de Riemann por pontos médios com `float64`. Em uma direção q, o passo é Δq=(qmax−qmin)/n e a amostra é qᵢ=qmin+(i+1/2)Δq.

| Região | Domínio cartesiano | Sistema adicional |
|---|---|---|
| Cubo | [0,L]³ | — |
| Esfera | x²+y²+z²≤R² | 0≤s≤R, 0≤θ≤2π, 0≤φ≤π |
| Cilindro | x²+y²≤R², 0≤z≤H | 0≤r≤R, 0≤θ≤2π, 0≤z≤H |
| Cone | x²+y²≤R²(1−z/H)², 0≤z≤H | 0≤r≤R(1−z/H), 0≤θ≤2π, 0≤z≤H |

- Cartesiano: J=1, w=χE ΔxΔyΔz. O indicador rejeita pontos médios externos.
- Cilíndrico: x=r cosθ, y=r senθ, J=r. No cilindro w=r ΔrΔθΔz.
- Cone: r=uR(1−z/H), 0≤u≤1; J efetivo=uR²(1−z/H)²; w=J efetivo ΔuΔθΔz.
- Esférico: x=s senφ cosθ, y=s senφ senθ, z=s cosφ; J=s² senφ. O ângulo polar φ parte de +z. w=J ΔsΔθΔφ.

O ponto médio do Jacobiano fornece um elemento aproximado de volume, não o volume geométrico exato de uma peça finita curva.

## 2. Densidade e propriedades

ρ₀ é positivo e finito. Densidade constante: ρ(z)=ρ₀. Densidade linear: −0,9≤a≤0,9; para a esfera, ρ(z)=ρ₀(1+az/R); para os outros sólidos principais, ρ(z)=ρ₀[2+a(z−zc)/hz], com zc=hz=metade da altura (L/2 no cubo). Assim, a=0 no segundo modelo dá 2ρ₀, não ρ₀.

A densidade é avaliada na posição cartesiana de cada ponto. Vₙ=Σw, Δm=ρ(z)w, Mₙ=ΣΔm, Qx=ΣxΔm, Qy=ΣyΔm, Qz=ΣzΔm e Cₙ=(Qx,Qy,Qz)/Mₙ. Comprimentos em m, pesos em m³, densidade em kg/m³, massa em kg e momentos em kg·m.

## 3. Referências independentes

| Sólido | Volume V | Centro homogêneo |
|---|---|---|
| Cubo | L³ | (L/2,L/2,L/2) |
| Esfera | 4πR³/3 | (0,0,0) |
| Cilindro | πR²H | (0,0,H/2) |
| Cone | πR²H/3 | (0,0,H/4) |

No modelo constante, M=ρ₀V. No linear: esfera M=ρ₀V e z̄=aR/5; cubo e cilindro M=2ρ₀V e z̄=h/2+ah/12 (h=L ou H); cone M=ρ₀V(2−a/2) e z̄=H/4+3aH/[40(2−a/2)]. Coordenadas horizontais mantêm os respectivos centros por simetria.

O erro absoluto é |qnum−qref|. O erro relativo divide pelo módulo da referência não nula; na interface, multiplica por 100 para porcentagem. O erro do centro é a distância euclidiana, normalizada por R, L ou max(R,H), conforme a região. Erros cartesianos podem oscilar com a resolução.

## 4. Paraboloide

A região é 0≤r≤R, 0≤θ≤2π, 0≤z≤f(r)=H(1−r²/R²). Referências: V=πR²H/2, centro geométrico (0,0,H/3).

Na dupla, cada contribuição é f(rᵢ)rᵢΔrΔθ. Na tripla, z=t f(r), 0≤t≤1, J efetivo=r f(r), e cada peso é rᵢΔrΔθ f(rᵢ)/n. O código soma de fato n² e n³ pesos. Como a integral vertical de 1 é exata pelo ponto médio, as duas somas coincidem até arredondamento. O erro radial permanece. O centro calculado corresponde a densidade uniforme.

## 5. Arquitetura e dados

| Módulo | Papel |
|---|---|
| geometria.py | Domínios, limites e indicadores |
| coordenadas.py | Transformações e Jacobianos |
| densidade.py | Distribuição constante e linear |
| integracao.py | Geração de grades, pesos, contribuições e redução |
| validacao.py | Fórmulas de referência e refinamento |
| didatica.py | Acumulados de pesos e contribuições por camada, comparação |
| paraboloide.py | Experiência dupla/tripla e inspeção de colunas |
| interface/ | Renderização, controles, identidade e explicação |
| app.py | Coordenação das chamadas e estado de sessão |

O integrador principal retorna `parametros`, `grandezas`, `discretizacao` e `estatisticas`. Pontos cartesianos têm forma `(n,n,n,3)`, máscaras, densidades e pesos têm `(n,n,n)`. Índices começam em zero; as grades curvilíneas também armazenam coordenadas paramétricas. A interface consulta a execução armazenada. Os acumulados percorrem z ou s em ordem crescente; volume e massa são somas de subconjuntos, não porcentagens interpoladas.

## 6. Limitações e continuidade

A interface limita a resolução a 40; a cena principal representa uma amostra determinística de até 3.000 pontos incluindo o selecionado. As integrações usam toda a grade. O módulo do paraboloide permanece independente. Não há importação STL/CAD nem integrador simbólico geral. A acessibilidade visual foi considerada, mas não certificada; tabelas oferecem alternativa à cena e a navegação por teclado deve ser conferida manualmente.

A suíte de testes está em `tests/`. O script `scripts/verificar_entrega.py` reproduz os experimentos e registra a saída dos testes. Consulte [evolução e perspectivas](evolucao.md) para o escopo desenvolvido e possíveis extensões. As evidências antigas e o [registro de atividades](Registros_Desenvolvimento_IntegraSol.docx) são históricos, com suas ressalvas originais.
