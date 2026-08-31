#!/usr/bin/env python3
"""
Cria bocas simples para a Sofia
Fundo transparente, tamanho 1080x360
"""
from PIL import Image, ImageDraw
import os

BOCA_DIR = "bocas"
os.makedirs(BOCA_DIR, exist_ok=True)

TAMANHO = (1080, 360)
FUNDO = (255, 255, 255, 0)
PRETO = (0, 0, 0, 255)

bocas = [
    ("boca_fechada", "linha"),
    ("boca_aberta", "aberta"),
    ("boca_surpresa", "o"),
    ("boca_sorriso", "sorriso"),
]

for nome, estilo in bocas:
    img = Image.new("RGBA", TAMANHO, FUNDO)
    draw = ImageDraw.Draw(img)
    
    if estilo == "linha":
        draw.line([340, 180, 740, 180], fill=PRETO, width=4)
    elif estilo == "aberta":
        draw.ellipse([400, 100, 680, 260], outline=PRETO, width=4)
    elif estilo == "o":
        draw.ellipse([440, 120, 640, 240], outline=PRETO, width=4)
    elif estilo == "sorriso":
        draw.arc([340, 100, 740, 260], 0, 180, fill=PRETO, width=4)
    
    caminho = os.path.join(BOCA_DIR, f"{nome}.png")
    img.save(caminho, "PNG")
    print(f"✅ {nome}.png")

print(f"\n🎉 {len(bocas)} bocas criadas em {BOCA_DIR}/")
