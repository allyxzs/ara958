<p align="center">
  <img src="assets/demo.gif" width="820" alt="Formigueiro em corte: formigas-robô atravessam o túnel entre o ninho e a câmara de comida, algumas carregando folhas">
</p>

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Túnel sinuoso entre duas câmaras subterrâneas, com formigas-robô e uma folha">
</p>

<h1 align="center">ARA 958 — Enxames Robóticos</h1>

<p align="center"><em>Ninguém comanda o conjunto — e mesmo assim a comida chega.</em></p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Formigueiro visto em corte com estratos de terra, pedras, túneis, câmaras e placar do enxame">
</p>

O **Enxames Robóticos** estuda como muitos robôs simples resolvem
juntos o complexo, **em simulação rotulada**: cada formiga-robô segue
só **regras locais** — separação, coesão e alinhamento (boids),
atração pelo alvo, leitura e depósito de **feromônio** numa grade que
evapora — e contorna pedras sem ter o mapa. Unidades podem **falhar no
meio** e o enxame segue trabalhando. O programa mede entregas,
**cobertura da área**, distância média e a força da trilha que emerge.
Tudo **100% na sua máquina**, em Python só com a biblioteca padrão.

> **Honestidade científica:** é um **modelo de brinquedo rotulado**.
> As formigas-robô são fictícias, a arena é inventada e nenhum robô
> real é controlado. Serve para estudar comportamento coletivo e
> tolerância a falhas — não prevê enxames de verdade.

É o agente **958** da família ARA (9xx — Inteligência & Pesquisa).

## A demonstração

`./bin/ara958 demo` solta 36 formigas-robô (seed fixa 958, data de
referência 2026-12-16) por 400 passos entre o ninho e a câmara de
comida, com 5 unidades falhando no passo 120 — sempre os mesmos
valores:

- **Entregas: 96** folhas trazidas ao ninho.
- **Cobertura: 31,4%** da arena (88 de 280 células visitadas) — o
  enxame concentra esforço na trilha em vez de vagar.
- **31 robôs ativos, 5 falhos**: a falha é tolerada, ninguém para
  para consertar ninguém.
- **Feromônio máximo: 11,95**, com 78 células marcadas pela trilha.

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Gráfico SVG gerado pelo próprio código: entregas acumuladas e cobertura da arena por passo da simulação">
</p>

## Como rodar

Requer Python 3.10+ (zero dependências).

```sh
./bin/ara958 demo                            # enxame fictício da demo
./bin/ara958 simular exemplo/cenario.json    # os seus parâmetros
./bin/ara958 simular --n-robos 60 --falhas 15
./bin/ara958 grafico assets/grafico.svg      # curvas SVG da demo
./bin/ara958 serve                           # formigueiro em 127.0.0.1:9580
./bin/ara958 --version
make check                                   # testes + gráfico byte a byte
```

Na página, o formigueiro em corte anima os quadros reais da simulação:
ajuste robôs, falhas e passos e solte o enxame de novo.

## Parâmetros

Veja `exemplo/cenario.json`; campos omitidos usam os da demo:

```json
{"n_robos": 36, "passos": 400, "falhas": 5, "passo_falha": 120,
 "velocidade": 1.4, "seed": 958}
```

## API local (só 127.0.0.1:9580)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara958","porta":9580,...}` |
| `GET /api/demo` | simulação completa (resumo, série e quadros) |
| `POST /api/simular` | simulação com os parâmetros enviados |

## Testes

```sh
python3 -m unittest discover -s tests -v   # 13 testes: núcleo,
        # determinismo, falhas, feromônio, gráfico e servidor
```

## Privacidade

Local e privado: o servidor escuta só em `127.0.0.1`, sem rede
externa, sem CDN, sem telemetria e sem dependências.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja `LICENSE`.
