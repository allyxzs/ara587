#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) da saída real da demo.

Cena: a mochila de trilha (tampa, fitas, fivelas, mosquetões) ao lado do
checklist plastificado pendurado por uma argola; no GIF os itens da
trilha vão sendo marcados até os 6/8 da demo, e os dois que faltam
aparecem como bloqueio.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from radicais import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 820, 460
MATA, MATA_ESC, LARANJA, LARANJA_ESC, COSTURA = (
    (51, 81, 58), (34, 57, 42), (201, 106, 38), (156, 71, 19),
    (242, 234, 216))
PAPEL, TINTA, VERDE, VERMELHO, METAL, AMARELO = (
    (250, 247, 236), (36, 51, 31), (46, 125, 79), (179, 64, 46),
    (185, 194, 201), (232, 177, 60))


def fonte(tamanho, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                    if negrito else
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def mosqueton(d, cx, cy, cor=METAL):
    d.rounded_rectangle([cx - 11, cy - 24, cx + 11, cy + 24], 11,
                        outline=cor, width=5)
    d.line([cx + 11, cy - 12, cx + 11, cy + 12], fill=(125, 136, 145), width=4)


def cena(demo, marcados_ate=6, mostrar_bloqueio=True):
    im = Image.new("RGB", (W, H), MATA)
    d = ImageDraw.Draw(im)
    for raio in (90, 150, 210):  # curvas de nível do fundo
        d.ellipse([-raio, -raio // 2, raio, raio // 2], outline=(62, 96, 70), width=2)
        d.ellipse([W - raio, H - raio // 2, W + raio, H + raio // 2],
                   outline=(62, 96, 70), width=2)
    d.text((W // 2, 30), "ARA 587 — Esportes Radicais", font=fonte(27, True),
           fill=COSTURA, anchor="mm")
    d.text((W // 2, 58), "a mochila que organiza a aventura antes de sair de casa",
           font=fonte(14), fill=(207, 224, 194), anchor="mm")

    # ---- mochila (esquerda) ----
    d.rounded_rectangle([88, 108, 368, 392], 90, fill=LARANJA,
                        outline=(110, 47, 11), width=3)
    d.rounded_rectangle([128, 84, 328, 176], 46, fill=(217, 124, 51),
                        outline=(110, 47, 11), width=3)  # tampa
    d.rectangle([178, 108, 278, 134], fill=COSTURA, outline=(138, 106, 58), width=2)
    d.text((228, 121), "ARA · 587", font=fonte(14, True), fill=(110, 47, 11),
           anchor="mm")
    for x in (140, 300):  # fitas + fivelas
        d.rectangle([x, 160, x + 16, 268], fill=MATA)
        for y in range(164, 264, 10):
            d.line([x + 2, y, x + 2, y + 5], fill=(207, 224, 194), width=2)
            d.line([x + 14, y, x + 14, y + 5], fill=(207, 224, 194), width=2)
        d.rectangle([x - 5, 262, x + 21, 284], outline=(50, 50, 50), width=4)
    for x in range(118, 340, 9):  # zíper
        d.line([x, 196, x + 4, 196], fill=(68, 68, 68), width=4)
    # bolso frontal com as aventuras reais
    d.rounded_rectangle([116, 216, 340, 372], 16, fill=(170, 84, 26),
                        outline=COSTURA, width=2)
    d.text((228, 232), "BOLSO FRONTAL · AVENTURAS", font=fonte(11, True),
           fill=(255, 225, 184), anchor="mm")
    y = 254
    for a in demo["aventuras"]["lista"]:
        if a["status"] == "passada":
            continue
        nome = {"trilha": "Trilha do Pico", "escalada": "Escalada",
                "rafting": "Rafting no Rio"}[a["modalidade"]]
        d.text((130, y), nome, font=fonte(13, True), fill=(253, 246, 227),
               anchor="lm")
        pct = str(a["checklist"]["pct"]).replace(".", ",")
        d.text((328, y), f"{a['dias_ate']}d · {pct}%", font=fonte(12),
               fill=(255, 225, 184), anchor="rm")
        y += 30
    eq = demo["equipamentos"]
    d.text((228, 352), f"revisões: {eq['revisoes_vencidas']} vencidas · "
                       f"{eq['revisoes_vencendo_30_dias']} vencendo",
           font=fonte(11), fill=(255, 225, 184), anchor="mm")
    mosqueton(d, 76, 250)
    mosqueton(d, 382, 300, cor=(255, 211, 77))

    # ---- checklist plastificado (direita, pendurado) ----
    trilha = next(a for a in demo["aventuras"]["lista"]
                  if a["modalidade"] == "trilha")
    itens = trilha["checklist"]["itens"]
    # ordem da animação: primeiro os marcados da demo, na ordem da lista
    ordem = [i for i in itens if i["marcado"]] + [i for i in itens if not i["marcado"]]
    marcados = {i["id"] for i in ordem[:marcados_ate]}
    mosqueton(d, 582, 104)
    d.rounded_rectangle([428, 124, 736, 404], 12, fill=PAPEL,
                        outline=(185, 178, 154), width=2)
    d.polygon([(500, 124), (600, 124), (520, 404), (440, 404)],
              fill=(255, 255, 255))  # brilho do plástico
    for x in (458, 692):
        d.ellipse([x, 136, x + 14, 150], fill=MATA_ESC)
    d.text((582, 158), "CHECKLIST · TRILHA", font=fonte(16, True),
           fill=(46, 70, 52), anchor="mm")
    y = 180
    for item in itens:
        feito = item["id"] in marcados
        d.rectangle([456, y - 8, 472, y + 8], outline=(120, 120, 100), width=2)
        if feito:
            d.line([458, y, 464, y + 6], fill=VERDE, width=3)
            d.line([464, y + 6, 472, y - 7], fill=VERDE, width=3)
        cor = VERDE if feito else TINTA
        d.text((482, y), item["rotulo"], font=fonte(13), fill=cor, anchor="lm")
        if feito:
            largura = d.textlength(item["rotulo"], font=fonte(13))
            d.line([482, y, 482 + largura, y], fill=VERDE, width=2)
        y += 22
    pct = round(100 * len(marcados) / len(itens), 1)
    d.rounded_rectangle([456, 346, 708, 360], 7, fill=(227, 221, 200))
    if marcados:
        d.rounded_rectangle([456, 346, 456 + 252 * pct / 100, 360], 7,
                            fill=VERDE if pct == 100 else (196, 106, 27))
    if mostrar_bloqueio and marcados_ate >= 6:
        d.rectangle([456, 368, 708, 396], outline=VERMELHO, width=3)
        d.text((582, 382), "BLOQUEIO: lanterna + aviso ao contato",
               font=fonte(11, True), fill=VERMELHO, anchor="mm")
    else:
        d.text((582, 382), f"{len(marcados)}/{len(itens)} · "
                           f"{str(pct).replace('.', ',')}%",
               font=fonte(14, True), fill=(46, 70, 52), anchor="mm")

    d.text((W // 2, 428), "organização apenas — não avalia risco real nem "
                          "substitui instrução profissional",
           font=fonte(13, True), fill=(247, 232, 184), anchor="mm")
    d.text((W // 2, 448), "100% local · 127.0.0.1:5870 · sem conta, sem nuvem",
           font=fonte(12), fill=(169, 195, 154), anchor="mm")
    return im


def main():
    demo = core.demo()
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    cena(demo, marcados_ate=6).save(os.path.join(raiz, "assets/print.png"))
    quadros = ([cena(demo, 0, mostrar_bloqueio=False)] * 2
               + [cena(demo, n, mostrar_bloqueio=False) for n in range(1, 7)]
               + [cena(demo, 6)] * 4)
    quadros[0].save(os.path.join(raiz, "assets/demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=460, loop=0)
    print(f"print.png e demo.gif gerados ({len(quadros)} quadros)")


if __name__ == "__main__":
    main()
