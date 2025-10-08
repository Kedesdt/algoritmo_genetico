# Jogo de Corrida com Rede Neural e Algoritmo Genético

Este projeto implementa um experimento onde uma rede neural aprende a dirigir (controlar um carrinho) usando um algoritmo genético para evoluir os pesos da rede. O objetivo é demonstrar como técnicas de aprendizado baseadas em evolução podem ser aplicadas a um problema de controle simples.

Principais ideias:

- Rede neural (implementada em `NeuralNet.py`) usada para decidir ações a partir de entradas (sensores/imagens/distâncias).
- Algoritmo genético que cria uma população de redes, avalia seu desempenho no jogo e gera novas gerações selecionando e mutando indivíduos.
- Código do jogo / simulação em `jogocorrida.py` e scripts de execução como `run.py` e `corridaloop*.py`.

Requisitos

- Python 3.10+ (verifique sua versão com `python --version`).
- Dependências listadas em `requirements.txt`.

Como executar (Windows / PowerShell)

1. Crie um ambiente virtual:

```powershell
python -m venv .venv
```

2. Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. Instale as dependências:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Rode o projeto (entrypoint):

```powershell
python run.py
# ou, em algumas configurações, 'python run' também pode funcionar
```

Estrutura rápida dos arquivos

- `run.py` - ponto de entrada para treinar/rodar a simulação.
- `jogocorrida.py` - lógica do jogo / simulação.
- `NeuralNet.py` - implementação da rede neural usada pelos agentes.
- `corridaloop.py`, `corridaloop2.py`, `corridaloop3.py` - variantes/loops de execução/treino.
- arquivos de imagem (`pista.png`, `p1.png`, `carrinho*.png`, etc.) usados como assets.
- `requirements.txt` - lista de dependências Python.

Notas e dicas

- Ao rodar o jogo ele leva um tempo para calculas a matriz de distancia usada para calcular o desempenho, parece que travou mas não travou.
- Ajuste parâmetros do algoritmo genético (tamanho da população, taxa de mutação, número de gerações) nos arquivos de configuração/constantes do projeto para experimentar diferentes comportamentos.
- Caso precise depurar ou modificar a entrada da rede (sensores vs. pixels), verifique como as observações são geradas em `jogocorrida.py`.
- Se ocorrerem erros de importação, confirme que o ambiente virtual está ativo e que as dependências foram instaladas corretamente.

Contribuições

- Sinta-se à vontade para abrir issues ou criar melhorias. Pequenas contribuições: ajustes de parâmetros, visualizações, salvar/ carregar modelos, implementar seleção cruzada diferente, etc.

Licença

- Use conforme desejar. Se quiser, adicione uma licença específica ao projeto (`LICENSE`).

Boa exploração — divirta-se testando e evoluindo suas redes!
