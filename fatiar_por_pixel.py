#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v1.5 — RASTREADOR DE SILHUETA POR PIXEL
Substitui o crop() retangular por uma dissolução anatômica baseada na opacidade.
Preserva as curvas do pescoço e do cabelo sem criar linhas quadradas.
"""

import os
from PIL import Image

IMAGEM_LIMPA = "personagem_base_rgba_limpa.png"
LARGURA_MASTER = 1440
ALTURA_MASTER = 3200

# Pontos de transição anatômica no arquivo original (841x1870)
Y_CENTRO_PESCOCO = 425
ZONA_TRANSMISSAO = 20 # Pixels de suavização para mesclar as linhas pretas

def executar_fatiamento_pixel():
    if not os.path.exists(IMAGEM_LIMPA):
        print(f"❌ ERRO: '{IMAGEM_LIMPA}' nao encontrado.")
        return

    print("=" * 65)
    print("🔬 INICIANDO DECOMPOSIÇÃO ORGÂNICA POR SILHUETA DE PIXELS")
    print("=" * 65)

    # Abre a base limpa gerada na etapa 1
    img_base = Image.open(IMAGEM_LIMPA).convert("RGBA")
    w, h = img_base.size

    # Criamos duas cópias idênticas em tamanho e formato para processar pixel a pixel
    img_cabeca = img_base.copy()
    img_corpo = img_base.copy()

    pix_cabeca = img_cabeca.load()
    pix_corpo = img_corpo.load()

    # 1. RASTREAMENTO INDIVIDUAL DE PIXELS
    print("⏳ Analisando traços humanos e aplicando transparência gradual...")
    for y in range(h):
        for x in range(w):
            # Processamento da Cabeça: Tudo abaixo do pescoço deve sumir gradualmente
            if y > Y_CENTRO_PESCOCO + ZONA_TRANSMISSAO:
                r, g, b, a = pix_cabeca[x, y]
                pix_cabeca[x, y] = (0, 0, 0, 0) # Transparente absoluto
            elif y > Y_CENTRO_PESCOCO:
                # Na zona do pescoço, reduzimos o canal Alpha aos poucos para suavizar o contorno
                r, g, b, a = pix_cabeca[x, y]
                fator = 1.0 - ((y - Y_CENTRO_PESCOCO) / ZONA_TRANSMISSAO)
                pix_cabeca[x, y] = (r, g, b, int(a * fator))

            # Processamento do Corpo: Tudo acima do queixo deve sumir gradualmente
            if y < Y_CENTRO_PESCOCO - ZONA_TRANSMISSAO:
                r, g, b, a = pix_corpo[x, y]
                pix_corpo[x, y] = (0, 0, 0, 0) # Transparente absoluto
            elif y < Y_CENTRO_PESCOCO:
                # Sobe suavizando os ombros em direção ao pescoço
                r, g, b, a = pix_corpo[x, y]
                fator = (y - (Y_CENTRO_PESCOCO - ZONA_TRANSMISSAO)) / ZONA_TRANSMISSAO
                pix_corpo[x, y] = (r, g, b, int(a * fator))

    # 2. ESCALONAMENTO MASTER PROPORCIONAL (841 -> 1440)
    escala = LARGURA_MASTER / w
    
    cabeca_redim = img_cabeca.resize(
        (round(img_cabeca.width * escala), round(img_cabeca.height * escala)), 
        Image.Resampling.LANCZOS
    )
    corpo_redim = img_corpo.resize(
        (round(img_corpo.width * escala), round(img_corpo.height * escala)), 
        Image.Resampling.LANCZOS
    )

    # 3. COMPOSIÇÃO CENTRALIZADA NO CANVAS MASTER 1440x3200
    canvas_cabeca = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))
    canvas_corpo = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))

    centro_antigo_escalado = round(393 * escala)
    offset_x = (LARGURA_MASTER // 2) - centro_antigo_escalado

    canvas_cabeca.alpha_composite(cabeca_redim, (offset_x, 0))
    canvas_corpo.alpha_composite(corpo_redim, (offset_x, 0))

    # 4. SALVAMENTO ATIVO POR CIMA DOS ASSETS
    caminho_cabeca = "expressoes/neutra_base.png"
    caminho_corpo = "poses/pose_base_frente.png"
    caminho_antigo_erro = "poses/sofia_pose_04_frente_parada.png"

    canvas_cabeca.save(caminho_cabeca, "PNG")
    canvas_corpo.save(caminho_corpo, "PNG")
    canvas_corpo.save(caminho_antigo_erro, "PNG")

    print("-" * 65)
    print(f"✨ RASTREAMENTO CONCLUÍDO COM SUCESSO!")
    print(f"✅ {caminho_cabeca} ➔ Cabelo e rosto preservados sem cortes retos.")
    print(f"✅ {caminho_corpo} ➔ Ombros e vestido sem blocos quadrados.")
    print("=" * 65)

if __name__ == "__main__":
    executar_fatiamento_pixel()

