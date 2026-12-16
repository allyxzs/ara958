"""CLI do ARA 958: demo, simular, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, DATA_REFERENCIA, grafico_svg, simular
from .server import PORTA_PADRAO, servir


def imprimir_resultado(r: dict) -> None:
    p, s = r["parametros"], r["resumo"]
    print("ARA 958 — Enxames Robóticos (formigueiro em corte)")
    print(AVISO)
    print(f"data_referencia: {DATA_REFERENCIA} (fixa, demo determinística)")
    print(
        f"parametros: n_robos={p['n_robos']} passos={p['passos']} "
        f"falhas={p['falhas']} (no passo {p['passo_falha']}) "
        f"velocidade={p['velocidade']} seed={p['seed']}"
    )
    print(f"entregas: {s['entregas']}")
    print(f"cobertura_pct: {s['cobertura_pct']} "
          f"({s['celulas_visitadas']}/{s['celulas_totais']} células)")
    print(f"robos_ativos: {s['robos_ativos']}  robos_falhos: {s['robos_falhos']}")
    print(f"distancia_media: {s['distancia_media']}")
    print(f"feromonio_max: {s['feromonio_max']} "
          f"({s['celulas_com_feromonio']} células com trilha)")
    print("serie (passo: entregas/cobertura%):")
    print("  " + " · ".join(
        f"{item['passo']}: {item['entregas']}/{item['cobertura_pct']}%"
        for item in r["serie"][::4]))
    print(f"veredito: {r['veredito']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara958",
        description=(
            "ARA 958 — Enxames Robóticos (formigueiro em corte). "
            "Enxame simulado e rotulado: regras locais, feromônio e "
            "falha de unidades. Sem robôs reais, sem rede."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara958 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="enxame fictício da demo (36 robôs, seed 958)")

    p_sim = sub.add_parser("simular", help="simula com parâmetros de um arquivo JSON e/ou flags")
    p_sim.add_argument("arquivo", nargs="?", help="JSON de parâmetros (veja exemplo/cenario.json)")
    p_sim.add_argument("--n-robos", type=int, default=None)
    p_sim.add_argument("--passos", type=int, default=None)
    p_sim.add_argument("--falhas", type=int, default=None)
    p_sim.add_argument("--passo-falha", type=int, default=None)
    p_sim.add_argument("--velocidade", type=float, default=None)
    p_sim.add_argument("--seed", type=int, default=None)

    p_graf = sub.add_parser("grafico", help="curvas SVG da demo")
    p_graf.add_argument("arquivo", nargs="?", help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser("serve", help=f"formigueiro web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(simular())
        elif args.comando == "simular":
            parametros: dict = {}
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    parametros = json.load(f)
                if not isinstance(parametros, dict):
                    raise ValueError("arquivo precisa conter um objeto JSON de parâmetros")
            for campo in ("n_robos", "passos", "falhas", "passo_falha",
                          "velocidade", "seed"):
                valor = getattr(args, campo)
                if valor is not None:
                    parametros[campo] = valor
            imprimir_resultado(simular(parametros))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
