# Guia de execução

## Instalação

Utilize Python 3.12 de 64 bits. No diretório que contém `app.py`, crie um ambiente virtual. A instalação das dependências requer internet; não copie `.venv` entre computadores.

Linux/macOS:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Use `http://localhost:8501`. Mantenha o terminal aberto; `Ctrl+C` encerra o servidor. Nas próximas execuções, basta repetir o último comando. Não é necessário ativar a venv. `requirements.txt` fixa as dependências diretas; `requirements-lock.txt` é um registro histórico de ambiente Linux, não uma garantia de portabilidade.

## Explorar

1. A tela inicial mostra a geometria selecionada sem executar a integração. A barra lateral configura o laboratório e pode ser recolhida pelo controle nativo.
2. Escolha sólido, coordenadas, dimensões, densidade e n. Clique em **Calcular**.
3. Gire a cena, selecione índices i, j, k e consulte o peso de volume, densidade local e contribuição de massa. Alterar os índices não refaz o cálculo.
4. Em **Como calculou?**, percorra Modelo, Integral, Divisão, Contribuição, Soma e Refinamento. A soma utiliza camadas reais da última execução. Solicite a comparação de sistemas, quando disponível.
5. Em **Integral dupla e tripla**, configure o paraboloide pelos controles próprios e clique em **Comparar integrais**. Alterne a representação e inspecione uma coluna.
6. Em **Sobre o projeto**, consulte autoria, metodologia e repositório.

Ao alterar parâmetros sem calcular, os resultados anteriores permanecem identificados. **Restaurar exemplo** repõe a esfera cartesiana original e calcula. O paraboloide tem estado independente.

## Conferências rápidas

| Experimento | Resultado de referência |
|---|---|
| Esfera cartesiana R=2, ρ₀=1, n=40 | V≈33,552 m³; erro≈0,124375% |
| Célula (20,20,20) na configuração acima | ponto (0,05; 0,05; 0,05) m; peso 0,001 m³ |
| Célula (0,0,0) na mesma esfera | rejeitada; peso e massa nulos |
| Cubo L=1, ρ₀=7850, n=40 | V=1 m³; M=7850 kg |
| Esfera esférica R=2, ρ₀=1000, a=0,8, n=40 | centro z próximo de 0,32 m |
| Cubo L=2, ρ₀=1; soma de 50% das camadas em n=40 | V=4 m³; M=4 kg |
| Paraboloide R=2, H=4, n=20 | V≈25,164157 m³ em ambas as somas |

## Testes

Linux/macOS: `.venv/bin/python -m pytest -q`.

Windows: `.\.venv\Scripts\python.exe -m pytest -q`.

Para registrar resultados reais, consulte [verificação da entrega](verificacao_entrega.md).

## Solução de problemas

| Sintoma | Ação |
|---|---|
| Python não encontrado | Verifique a versão; no Windows, `py -0p`. |
| Módulo ausente | Instale os requisitos com o mesmo Python utilizado para executar. |
| Porta ocupada | Encerre a instância anterior ou acrescente `--server.port 8502`. |
| Cena não aparece | Verifique WebGL e aceleração gráfica; use tabelas e índices como alternativa. |
| Favicon antigo | Recarregue sem cache (`Ctrl+Shift+R`). |
| Resultado não atualiza | Clique em Calcular ou Comparar integrais na experiência correspondente. |

A instalação e a renderização em cada computador precisam ser verificadas localmente. Não confunda aprovação do AppTest com teste visual completo em navegador.
