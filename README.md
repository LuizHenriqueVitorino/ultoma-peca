# A Última Peça

Jogo gráfico local para dois jogadores, feito em Python com Tkinter.

## Como jogar

- O tabuleiro começa com 15 peças em uma grade de 5 colunas por 3 linhas.
- A peça vermelha fica no centro do tabuleiro.
- Em cada turno, o jogador seleciona de 1 a 3 peças específicas e clica em **Retirar selecionadas**.
- Os jogadores alternam turnos após cada jogada válida.
- Quem selecionar e retirar a peça vermelha perde; o outro jogador vence.

## Executar

Tenha Python 3.10 ou superior com suporte ao Tkinter instalado. Na pasta do projeto, execute:

```powershell
python main.py
```

Não há dependências externas.

## Estrutura

```text
ultima-peca/
├── main.py                 # Inicialização e composição do aplicativo
└── game/
    ├── domain.py           # Estado, regras e validação de jogadas
    ├── controller.py       # Coordena domínio e interface
    └── ui/
        └── tkinter_view.py # Janela e desenho do tabuleiro
```

A lógica do jogo não depende de Tkinter. O controller conversa com uma interface definida por protocolo, e a view cuida apenas da interação e da apresentação.

