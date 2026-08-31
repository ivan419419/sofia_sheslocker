#!/usr/bin/env python3
"""
Cria expressões faciais simples para a Sofia
Fundo transparente, tamanho 1080x1350
"""
from PIL import Image, ImageDraw
import os

EXPR_DIR = "expressoes/sem_fundo"
os.makedirs(EXPR_DIR, exist_ok=True)

TAMANHO = (1080, 1350)
FUNDO = (255, 255, 255, 0)  # Transparente
PRETO = (0, 0, 0, 255)

expressoes = ["neutra", "atenta", "pensativa", "surpresa", "alegre", "triste", "brava"]

for nome in expressoes:
    img = Image.new("RGBA", TAMANHO, FUNDO)
    draw = ImageDraw.Draw(img)
    
    # Olhos (simples pontos)
    if nome == "neutra":
        draw.ellipse([350, 400, 420, 470], fill=PRETO)
        draw.ellipse([660, 400, 730, 470], fill=PRETO)
    elif nome == "atenta":
        draw.ellipse([340, 390, 430, 480], fill=PRETO)
        draw.ellipse([650, 390, 740, 480], fill=PRETO)
    elif nome == "pensativa":
        draw.ellipse([350, 400, 420, 470], fill=PRETO)
        draw.ellipse([660, 400, 730, 470], fill=PRETO)
        draw.line([400, 520, 400, 580], fill=PRETO, width=3)
    elif nome == "surpresa":
        draw.ellipse([330, 380, 440, 490], fill=PRETO)
        draw.ellipse([640, 380, 750, 490], fill=PRETO)
    elif nome == "alegre":
        draw.arc([330, 380, 440, 490], 0, 180, fill=PRETO, width=5)
        draw.arc([640, 380, 750, 490], 0, 180, fill=PRETO, width=5)
    elif nome == "triste":
        draw.arc([330, 400, 440, 510], 180, 360, fill=PRETO, width=5)
        draw.arc([640, 400, 750, 510], 180, 360, fill=PRETO, width=5)
    elif nome == "brava":
        draw.line([330, 380, 440, 430], fill=PRETO, width=5)
        draw.line([640, 430, 750, 380], fill=PRETO, width=5)
    
    caminho = os.path.join(EXPR_DIR, f"{nome}.png")
    img.save(caminho, "PNG")
    print(f"✅ {nome}.png")

print(f"\n🎉 {len(expressoes)} expressões criadas em {EXPR_DIR}/")
