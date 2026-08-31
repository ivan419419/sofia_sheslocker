#!/usr/bin/env python3
import os
from PIL import Image

IMAGEM_MATRIZ = "personagem_base.png"

def analisar():
    if not os.path.exists(IMAGEM_MATRIZ):
        print(f"❌ Erro: {IMAGEM_MATRIZ} não encontrada.")
        return

    img = Image.open(IMAGEM_MATRIZ).convert("RGBA")
    w, h = img.size
    pix = img.load()

    print("=" * 60)
    print("🔍 MAPEAMENTO ANATÔMICO DA MATRIZ")
    print("=" * 60)

    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a > 15 and not (r > 250 and g > 250 and b > 250):
                xs.append(x)
                ys.append(y)

    if not xs:
        print("❌ Nenhuma silhueta detectada.")
        return

    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    centro_x = (x_min + x_max) // 2

    # Busca o pescoço (menor largura entre 35% e 50% da altura)
    z_ini = y_min + int((y_max - y_min) * 0.35)
    z_fim = y_min + int((y_max - y_min) * 0.50)
    larguras = []
    for y in range(z_ini, z_fim):
        lx = [x for x in range(x_min, x_max) if pix[x, y][3] > 50]
        if lx:
            larguras.append((y, max(lx) - min(lx)))

    ancora_y = sorted(larguras, key=lambda i: i[1])[0][0]
    escala = 3200 / (y_max - y_min)
    ancora_normalizada = int((ancora_y - y_min) * escala)
    centro_x_canvas = int(centro_x * (1440 / w))

    print(f"📏 Resolução Original: {w}x{h} px")
    print(f"👤 Silhueta: X({x_min}-{x_max}) Y({y_min}-{y_max})")
    print(f"📍 Centro Horizontal: X = {centro_x} px")
    print(f"🎯 Âncora Pescoço: Y = {ancora_y} px")
    print(f"🚀 Escala p/ 1440×3200: {escala:.4f}")
    print(f"📐 Âncora Normalizada Y: {ancora_normalizada} px")
    print(f"📐 Centro X Normalizado: {centro_x_canvas} px")
    print("=" * 60)

    # Salva dados para o fatiamento
    with open("dados_geometria.txt", "w") as f:
        f.write(f"{x_min},{x_max},{y_min},{y_max},{ancora_y},{centro_x},{escala:.4f},{ancora_normalizada},{centro_x_canvas}")

    print("\n✅ Dados salvos em dados_geometria.txt — pronto para fatiar!")

if __name__ == "__main__":
    analisar()
