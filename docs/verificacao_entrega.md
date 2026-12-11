# Verificação da entrega

## Evidências reproduzíveis

A partir da raiz do projeto, com as dependências instaladas:

```bash
.venv/bin/python scripts/verificar_entrega.py
```

No Windows: `.\.venv\Scripts\python.exe scripts\verificar_entrega.py`.

O script executa `pytest -q`, mostra a saída e, somente se a suíte passar, registra a saída real e resultados numéricos da configuração local em `docs/evidencias/`. Os resultados incluem data UTC, commit de base, indicação de alterações locais, versões das dependências e referências. Não existe contagem de testes pré-preenchida. Arquivos gerados: `testes.txt` e `resultados.json`.

## Aceitação manual (registrar após executar)

- [ ] Abrir em uma sessão nova e conferir a prévia sem cálculo.
- [ ] Verificar os sete pares de sólido/sistema e o caso de densidade alta.
- [ ] Inverter o sinal de a na esfera e conferir o deslocamento do centro.
- [ ] Selecionar uma célula rejeitada e uma aceita, conferindo os pesos.
- [ ] Alterar parâmetros sem calcular; verificar o aviso e a preservação do resultado.
- [ ] Reduzir n de 40 para 10 e conferir o reajuste dos índices.
- [ ] Percorrer as seis etapas do guia; soma de 0% nula e 100% igual ao resultado.
- [ ] Comparar sistemas com mesma configuração; conferir o paraboloide e sua coluna.
- [ ] Navegar por teclado, conferir foco, contraste, rótulos e leitura das tabelas.
- [ ] Recolher/reabrir parâmetros, verificar cabeçalho, favicon e janela estreita.
- [ ] Executar em outro computador com instalação limpa e testar sem internet após instalar dependências.
- [ ] Fazer três ensaios completos da demonstração e preparar uma gravação de contingência, se necessário.

Opcionalmente, guarde capturas reais de tela em `docs/assets/capturas/`: início, laboratório, modo guiado e paraboloide. Não utilize mockups como evidência de execução. A verificação manual não é substituída por pytest.

## Entrega

Registre as evidências e a documentação em um commit. Revise o Pull Request para `main`, confira possíveis conflitos e repita os testes após integrar. Não altere a cronologia do registro histórico nem declare como verificados ambientes que não foram testados.
