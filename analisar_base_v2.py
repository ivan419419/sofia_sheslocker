#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v1.0 — ETAPA 1: ANALISADOR DE SILHUETA RGBA
Abre a imagem base, remove o fundo branco espúrio da IA de forma controlada
e extrai a bounding box e o centro real da personagem.
"""

import os
from PIL import Image

IMAGEM_ORIGINAL = "personagem_base.png"

def executar_analise():
    if not os.path.exists(IMAGEM_ORIGINAL):
        print(f"❌ ERRO: O arquivo '{IMAGEM_ORIGINAL}' nao foi encontrado nesta pasta.")
        return

    print("=" * 65)
    print("🧠 INICIANDO PROCESSO DE NORMALIZACAO GEOMETRICA — SOFIA SHESLOCKER")
    print("=" * 65)

    # 1. Carrega e garante o modo RGB para processar a remoção de fundo claro
    img_bruta = Image.open(IMAGEM_ORIGINAL).convert("RGB")
    w, h = img_bruta.size
    
    # Cria uma nova imagem transparente (RGBA) do mesmo tamanho
    img_rgba = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    
    pixels_brutos = img_bruta.load()
    pixels_rgba = img_rgba.load()

    # 2. Varredura com tolerância para remover fundos quase-brancos (comuns em IAs)
    TOLERANCIA_FUNDO = 240
    xs_desenho = []
    ys_desenho = []

    for y in range(h):
        for x in range(w):
            r, g, b = pixels_brutos[x, y]
            
            # Se o pixel não for um tom de branco/fundo claro, ele é parte da personagem
            if not (r > TOLERANCIA_FUNDO and g > TOLERANCIA_FUNDO and b > TOLERANCIA_FUNDO):
                pixels_rgba[x, y] = (r, g, b, 255) # Copia mantendo opaco
                xs_desenho.append(x)
                ys_desenho.append(y)
            else:
                # Transparente absoluto para o fundo
                pixels_rgba[x, y] = (0, 0, 0, 0)

    if not xs_desenho:
        print("❌ ERRO CRÍTICO: Nenhum traço da personagem foi detectado com a tolerancia atual.")
        return

    # 3. Mapeamento da Bounding Box Real (A silhueta humana da Sofia)
    x_min, x_max = min(xs_desenho), max(xs_desenho)
    y_min, y_max = min(ys_desenho), max(ys_desenho)
    
    largura_real = x_max - x_min + 1
    altura_real = y_max - y_min + 1
    centro_x_real = round((x_min + x_max) / 2)

    # 4. Salva uma versão temporária de teste com transparência REAL
    img_rgba.save("personagem_base_rgba_limpa.png", "PNG")

    print(f"📦 Dimensoes do Canvas Original : {w} x {h} px")
    print(f"📐 Limites Reais da Sofia (Tinta):")
    print(f"   X: {x_min} ate {x_max} | Largura Real: {largura_real} px")
    print(f"   Y: {y_min} ate {y_max} | Altura Real : {altura_real} px")
    print(f"🎯 Centro Horizontal Real (X)   : {centro_x_real} px")
    print("-" * 65)
    print("✅ Sucesso: Arquivo 'personagem_base_rgba_limpa.png' gerado com RGBA ativo!")
    print("=" * 65)

if __name__ == "__main__":
    executar_analise()

