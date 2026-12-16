#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) a partir da saída
REAL de `./bin/ara958 demo` — entregas e cobertura parseadas na hora.
Cena: formigueiro em corte, túneis, câmaras e formigas-robô."""
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = lambda t: ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", t)  # noqa: E731
SERIF = lambda t: ImageFont.truetype(FD + "DejaVuSerif.ttf", t)  # noqa: E731
MONO = lambda t: ImageFont.truetype(FD + "DejaVuSansMono.ttf", t)  # noqa: E731


def ler_demo():
    saida = subprocess.run([str(RAIZ / "bin" / "ara958"), "demo"],
                           capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    entregas = re.search(r"entregas: (\d+)", saida).group(1)
    cobertura = re.search(r"cobertura_pct: ([\d.]+)", saida).group(1)
    ativos = re.search(r"robos_ativos: (\d+)  robos_falhos: (\d+)", saida)
    if not ativos:
        sys.exit("demo inesperada: não parseei o placar")
    return entregas, cobertura, ativos.group(1), ativos.group(2)


def tunel(t):
    """Ponto do túnel principal (t de 0 a 1), sinuoso entre as câmaras."""
    x = 120 + t * 440
    y = 262 + math.sin(t * math.pi * 2.2) * 52
    return x, y


def formiga(d, x, y, rumo, folha, ativa=True):
    cor = (58, 36, 18) if ativa else (110, 95, 80)
    d.line([x - 6 * rumo, y + 4, x - 10 * rumo, y + 10], fill=(29, 18, 8), width=2)
    d.line([x, y + 4, x, y + 11], fill=(29, 18, 8), width=2)
    d.line([x + 6 * rumo, y + 4, x + 10 * rumo, y + 10], fill=(29, 18, 8), width=2)
    d.ellipse([x - 15, y - 6, x - 1, y + 6], fill=cor)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(84, 56, 26) if ativa else cor)
    hx = x + 7 * rumo
    d.ellipse([hx - 4, y - 5, hx + 4, y + 3], fill=cor)
    if folha:
        fx = x + 14 * rumo
        d.ellipse([fx - 8, y - 16, fx + 8, y - 7], fill=(127, 174, 90))


def cena(entregas, cobertura, ativos, falhos, progresso=0.5):
    img = Image.new("RGB", (L, A), (46, 29, 16))
    d = ImageDraw.Draw(img, "RGBA")
    estratos = [(107, 74, 42), (93, 61, 36), (74, 47, 27), (61, 39, 22), (46, 29, 16)]
    for i, cor in enumerate(estratos):
        d.rectangle([0, 64 + i * 74, 610, 64 + (i + 1) * 74], fill=cor)
    for gx in range(10, 606, 16):  # grama na superfície
        d.line([gx, 64, gx + 4, 50], fill=(127, 174, 90), width=3)
    for i in range(80):  # pedrinhas
        px, py = (i * 97) % 600 + 5, 80 + (i * 61) % 340
        d.ellipse([px, py, px + 4, py + 4], fill=(0, 0, 0, 60))
    pontos = [tunel(t / 60) for t in range(61)]
    d.line(pontos, fill=(36, 22, 8), width=40, joint="curve")
    d.line(pontos, fill=(138, 98, 56), width=29, joint="curve")
    for cx, nome in [(120, "NINHO"), (560, "COMIDA")]:
        d.ellipse([cx - 52, 198, cx + 52, 326], fill=(138, 98, 56),
                  outline=(36, 22, 8), width=5)
        d.text((cx, 340), nome, font=MONO(13), fill=(243, 226, 199), anchor="mm")
    for f in range(7):  # folhas empilhadas
        fx, fy = 532 + (f % 3) * 28, 292 - (f // 3) * 20
        d.ellipse([fx - 15, fy - 7, fx + 15, fy + 7], fill=(127, 174, 90))
    for px, py in [(340, 150), (340, 374)]:  # pedras contornadas
        d.ellipse([px - 52, py - 52, px + 52, py + 52], fill=(110, 110, 110),
                  outline=(76, 76, 76), width=4)
        d.ellipse([px - 34, py - 34, px - 6, py - 6], fill=(138, 138, 138))
    for i in range(18):  # formigas-robô em fila pelo túnel
        t = (progresso + i / 18) % 1.0
        x, y = tunel(t)
        y += ((i * 37) % 17) - 8
        formiga(d, x, y, 1 if i % 2 == 0 else -1, folha=(i % 2 == 1),
                ativa=not (i in (3, 11)))
    d.text((26, 10), "ARA 958 · Formigueiro em Corte", font=SERIF_B(24), fill=(243, 226, 199))
    d.text((26, 40), "Enxames Robóticos — enxame SIMULADO, regras locais e feromônio",
           font=SERIF(13), fill=(217, 189, 147))
    d.rectangle([626, 64, 796, 434], fill=(247, 236, 212), outline=(201, 168, 106), width=2)
    d.text((642, 80), "PLACAR DO ENXAME", font=MONO(12), fill=(122, 82, 40))
    linhas = [f"entregas   {entregas}", f"cobertura  {cobertura}%",
              f"ativos     {ativos}", f"falhos     {falhos}", "passos     400",
              "seed       958", "", "regras:", "separação", "coesão",
              "alinhamento", "feromônio", "", "ninguém comanda:", "a trilha emerge"]
    for i, linha in enumerate(linhas):
        d.text((642, 112 + i * 21), linha, font=MONO(13), fill=(74, 47, 27))
    return img


def main():
    dados = ler_demo()
    cena(*dados).save(RAIZ / "assets" / "print.png")
    quadros = [cena(*dados, progresso=p / 24) for p in range(24)]
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)
    print("assets gerados: print.png + demo.gif (24 quadros)")


if __name__ == "__main__":
    main()
