"""Núcleo do ARA 958: enxame SIMULADO e rotulado de formigas-robô.

Cada unidade segue só regras locais — separação, coesão e alinhamento
(boids), atração pelo alvo, leitura/depósito de feromônio numa grade e
um ruído com seed fixa. Ninguém tem o mapa: a trilha emerge do
conjunto. Unidades podem falhar no meio e o enxame segue sem elas.
É um modelo de brinquedo para estudar comportamento coletivo; não
controla robô nenhum.
"""

from __future__ import annotations

import math
import random

AVISO = (
    "SIMULAÇÃO rotulada: formigas-robô fictícias numa arena de brinquedo. "
    "Não controla robôs reais nem prevê enxames de verdade; serve para "
    "estudar regras locais, feromônio e tolerância a falhas."
)
DATA_REFERENCIA = "2026-12-16"

LARGURA, ALTURA = 100.0, 70.0
NINHO = (12.0, 35.0)
COMIDA = (88.0, 35.0)
PEDRAS = [(50.0, 18.0, 10.0), (50.0, 54.0, 10.0)]  # x, y, raio — passagem no meio
CELULA = 5.0  # grade de cobertura/feromônio: 20 x 14

PARAMETROS_DEMO = {
    "n_robos": 36,
    "passos": 400,
    "falhas": 5,
    "passo_falha": 120,
    "velocidade": 1.4,
    "seed": 958,
}

_LIMITES = {
    "n_robos": (1, 200),
    "passos": (10, 2000),
    "falhas": (0, 199),
    "passo_falha": (0, 2000),
    "velocidade": (0.2, 4.0),
}


def validar(entrada: dict | None) -> dict:
    p = dict(PARAMETROS_DEMO)
    if entrada:
        if not isinstance(entrada, dict):
            raise ValueError("parâmetros precisam ser um objeto JSON")
        desconhecidos = set(entrada) - set(PARAMETROS_DEMO)
        if desconhecidos:
            raise ValueError(f"parâmetros desconhecidos: {sorted(desconhecidos)}")
        p.update(entrada)
    for campo, (minimo, maximo) in _LIMITES.items():
        valor = p[campo]
        if not isinstance(valor, (int, float)) or isinstance(valor, bool):
            raise ValueError(f"'{campo}' precisa ser número")
        if not minimo <= valor <= maximo:
            raise ValueError(f"'{campo}' fora de {minimo}–{maximo}: {valor}")
    if p["falhas"] >= p["n_robos"]:
        raise ValueError("'falhas' precisa ser menor que 'n_robos' (alguém tem de sobrar)")
    if not isinstance(p["seed"], int) or isinstance(p["seed"], bool):
        raise ValueError("'seed' precisa ser inteiro")
    p["n_robos"], p["passos"] = int(p["n_robos"]), int(p["passos"])
    p["falhas"], p["passo_falha"] = int(p["falhas"]), int(p["passo_falha"])
    return p


def _celula(x: float, y: float) -> tuple[int, int]:
    return (min(int(x // CELULA), int(LARGURA // CELULA) - 1),
            min(int(y // CELULA), int(ALTURA // CELULA) - 1))


class _Robo:
    __slots__ = ("x", "y", "vx", "vy", "carregando", "ativo", "distancia")

    def __init__(self, x, y, vx, vy):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.carregando = False
        self.ativo = True
        self.distancia = 0.0


def simular(entrada: dict | None = None) -> dict:
    p = validar(entrada)
    rng = random.Random(p["seed"])
    robos = []
    for _ in range(p["n_robos"]):
        ang = rng.uniform(-0.7, 0.7)
        robos.append(_Robo(NINHO[0] + rng.uniform(-2, 2), NINHO[1] + rng.uniform(-4, 4),
                           math.cos(ang), math.sin(ang)))
    feromonio: dict[tuple[int, int], float] = {}
    visitadas: set[tuple[int, int]] = set()
    entregas = 0
    quadros: list[dict] = []
    serie: list[dict] = []

    def registrar(passo: int) -> None:
        quadros.append({
            "passo": passo,
            "robos": [[round(r.x, 1), round(r.y, 1), 1 if r.carregando else 0,
                       1 if r.ativo else 0] for r in robos],
        })
        total_celulas = int(LARGURA // CELULA) * int(ALTURA // CELULA)
        serie.append({
            "passo": passo,
            "entregas": entregas,
            "cobertura_pct": round(100 * len(visitadas) / total_celulas, 1),
            "ativos": sum(1 for r in robos if r.ativo),
        })

    registrar(0)
    for passo in range(1, p["passos"] + 1):
        if passo == p["passo_falha"]:
            for r in robos[:p["falhas"]]:
                r.ativo = False  # falha de unidade: para onde está
        for i, r in enumerate(robos):
            if not r.ativo:
                continue
            alvo = NINHO if r.carregando else COMIDA
            dx, dy = alvo[0] - r.x, alvo[1] - r.y
            norma = math.hypot(dx, dy) or 1.0
            fx, fy = dx / norma, dy / norma  # atração pelo alvo

            # Boids: separação, coesão e alinhamento com vizinhos próximos.
            vizinhos = [o for j, o in enumerate(robos)
                        if j != i and o.ativo and math.hypot(o.x - r.x, o.y - r.y) < 7]
            if vizinhos:
                for o in vizinhos:
                    d = math.hypot(o.x - r.x, o.y - r.y) or 0.1
                    if d < 2.5:
                        fx += (r.x - o.x) / d * 0.9
                        fy += (r.y - o.y) / d * 0.9
                cx = sum(o.x for o in vizinhos) / len(vizinhos)
                cy = sum(o.y for o in vizinhos) / len(vizinhos)
                fx += (cx - r.x) * 0.012
                fy += (cy - r.y) * 0.012
                fx += sum(o.vx for o in vizinhos) / len(vizinhos) * 0.25
                fy += sum(o.vy for o in vizinhos) / len(vizinhos) * 0.25

            # Feromônio: quem busca prefere o rumo com trilha mais forte.
            if not r.carregando and feromonio:
                rumo = math.atan2(r.vy, r.vx)
                melhor, melhor_valor = 0.0, 0.0
                for desvio in (-0.6, 0.0, 0.6):
                    sx = r.x + math.cos(rumo + desvio) * 5
                    sy = r.y + math.sin(rumo + desvio) * 5
                    valor = feromonio.get(_celula(
                        max(0.0, min(LARGURA - 0.1, sx)),
                        max(0.0, min(ALTURA - 0.1, sy))), 0.0)
                    if valor > melhor_valor:
                        melhor, melhor_valor = desvio, valor
                if melhor_valor > 0:
                    fx += math.cos(rumo + melhor) * 0.8
                    fy += math.sin(rumo + melhor) * 0.8

            # Pedras: repulsão suave, o enxame contorna pela passagem.
            for px, py, raio in PEDRAS:
                d = math.hypot(r.x - px, r.y - py)
                if d < raio + 4:
                    forca = (raio + 4 - d) / 4 * 1.6
                    fx += (r.x - px) / (d or 0.1) * forca
                    fy += (r.y - py) / (d or 0.1) * forca

            fx += rng.gauss(0, 0.16)
            fy += rng.gauss(0, 0.16)
            norma = math.hypot(fx, fy) or 1.0
            r.vx, r.vy = fx / norma, fy / norma
            r.x = max(1.0, min(LARGURA - 1.0, r.x + r.vx * p["velocidade"]))
            r.y = max(1.0, min(ALTURA - 1.0, r.y + r.vy * p["velocidade"]))
            r.distancia += p["velocidade"]
            visitadas.add(_celula(r.x, r.y))

            if r.carregando:
                cel = _celula(r.x, r.y)
                feromonio[cel] = min(12.0, feromonio.get(cel, 0.0) + 0.7)
                if math.hypot(r.x - NINHO[0], r.y - NINHO[1]) < 3.5:
                    r.carregando = False
                    entregas += 1
            elif math.hypot(r.x - COMIDA[0], r.y - COMIDA[1]) < 3.5:
                r.carregando = True

        for cel in list(feromonio):  # evaporação da trilha
            feromonio[cel] *= 0.996
            if feromonio[cel] < 0.02:
                del feromonio[cel]
        if passo % 25 == 0 or passo == p["passos"]:
            registrar(passo)

    total_celulas = int(LARGURA // CELULA) * int(ALTURA // CELULA)
    ativos = sum(1 for r in robos if r.ativo)
    return {
        "simulacao": True,
        "aviso": AVISO,
        "data_referencia": DATA_REFERENCIA,
        "parametros": p,
        "arena": {"largura": LARGURA, "altura": ALTURA,
                  "ninho": list(NINHO), "comida": list(COMIDA),
                  "pedras": [list(pedra) for pedra in PEDRAS]},
        "resumo": {
            "entregas": entregas,
            "cobertura_pct": round(100 * len(visitadas) / total_celulas, 1),
            "celulas_visitadas": len(visitadas),
            "celulas_totais": total_celulas,
            "robos_ativos": ativos,
            "robos_falhos": p["n_robos"] - ativos,
            "distancia_media": round(
                sum(r.distancia for r in robos) / len(robos), 1),
            "feromonio_max": round(max(feromonio.values(), default=0.0), 2),
            "celulas_com_feromonio": len(feromonio),
        },
        "serie": serie,
        "quadros": quadros,
        "veredito": (
            f"Enxame simulado: {entregas} entregas em {p['passos']} passos com "
            f"{ativos} de {p['n_robos']} robôs ativos — a trilha de feromônio "
            "emergiu das regras locais, sem ninguém comandar o conjunto."
        ),
    }


def grafico_svg() -> str:
    """Curvas determinísticas da demo: entregas e cobertura por passo."""
    r = simular()
    serie = r["serie"]
    largura, altura = 820, 460
    x0, x1, y0, y1 = 70, 780, 70, 390
    max_entregas = max(s["entregas"] for s in serie) or 1
    max_passo = serie[-1]["passo"] or 1

    def ponto(s, valor, maximo):
        x = x0 + (s["passo"] / max_passo) * (x1 - x0)
        y = y1 - (valor / maximo) * (y1 - y0)
        return f"{x:.1f},{y:.1f}"

    linha_entregas = " ".join(ponto(s, s["entregas"], max_entregas) for s in serie)
    linha_cobertura = " ".join(ponto(s, s["cobertura_pct"], 100) for s in serie)
    resumo = r["resumo"]
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#4a2f1b"/>',
        '<rect y="70" width="100%" height="90" fill="#5d3d24"/>',
        '<rect y="250" width="100%" height="90" fill="#3d2716"/>',
        '<text x="24" y="36" font-family="Georgia,serif" font-size="21" fill="#f3e2c7">'
        "ARA 958 · O enxame trabalhando (simulação)</text>",
        f'<text x="24" y="58" font-family="monospace" font-size="12" fill="#d9bd93">'
        f'{resumo["entregas"]} entregas · cobertura {resumo["cobertura_pct"]}% · '
        f'{resumo["robos_falhos"]} falhas toleradas · seed 958</text>',
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#d9bd93" stroke-width="2"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#d9bd93" stroke-width="2"/>',
        f'<polyline points="{linha_cobertura}" fill="none" stroke="#e0a458" stroke-width="3"/>',
        f'<polyline points="{linha_entregas}" fill="none" stroke="#a8d08d" stroke-width="3.5"/>',
    ]
    for s in serie[::4]:
        x = x0 + (s["passo"] / max_passo) * (x1 - x0)
        partes.append(
            f'<text x="{x:.0f}" y="{y1 + 20}" text-anchor="middle" '
            f'font-family="monospace" font-size="11" fill="#d9bd93">{s["passo"]}</text>')
    partes += [
        f'<text x="{x0}" y="{y1 + 42}" font-family="monospace" font-size="11" fill="#d9bd93">'
        "passos da simulação</text>",
        '<circle cx="560" cy="86" r="6" fill="#a8d08d"/>',
        '<text x="572" y="90" font-family="monospace" font-size="12" fill="#f3e2c7">'
        f'entregas acumuladas (máx. {max_entregas})</text>',
        '<circle cx="560" cy="110" r="6" fill="#e0a458"/>',
        '<text x="572" y="114" font-family="monospace" font-size="12" fill="#f3e2c7">'
        "cobertura da arena (%)</text>",
        f'<text x="24" y="{altura - 14}" font-family="monospace" font-size="11" fill="#d9bd93">'
        "regras locais + feromônio + falhas · modelo de brinquedo rotulado</text>",
        "</svg>",
    ]
    return "\n".join(partes) + "\n"
