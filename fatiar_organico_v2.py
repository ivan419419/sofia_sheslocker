#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v2.0 – SEPARAÇÃO ANATÔMICA COMPLEMENTAR
Substitui o crop() retangular por máscaras poligonais em RGBA.
Garante o queixo e cabelo intactos na cabeça e o corpo limpo sem restos de rosto.
"""
import os
import numpy as np
from PIL import Image, ImageDraw

BASE_IMAGEM = "personagem_base_rgba_limpa.png"
DIR_EXPRESSOES = "expressoes"
DIR_POSES = "poses"

LARGURA_MASTER = 1440
ALTURA_MASTER = 3200

# Coordenadas da curva anatômica do pescoço/gola (Proporção da imagem original)
CURVA_PESCOCO = [
    (245, 448), (270, 463), (295, 478), (320, 488), (345, 493),
    (370, 490), (395, 480), (420, 463), (445, 448)
]

# Polígonos para capturar as mechas laterais do cabelo que descem além do pescoço
CABELO_ESQ = [(145, 390), (165, 410), (185, 425), (205, 435), (215, 445), (200, 450), (180, 440), (160, 425), (145, 410)]
CABELO_DIR = [(485, 390), (505, 410), (515, 430), (505, 445), (490, 450), (475, 440), (485, 420)]

def gerar_mascara_cabeca(w, h):
    """Cria uma máscara binária onde 255 é Cabeça/Cabelo e 0 é Corpo."""
    mask = np.zeros((h, w), dtype=np.uint8)
    xs = np.arange(w)
    cx = [p[0] for p in CURVA_PESCOCO]
    cy = [p[1] for p in CURVA_PESCOCO]
    ys = np.interp(xs, cx, cy)
    
    for x in range(w):
        limite = max(0, min(h, int(round(ys[x]))))
        mask[:limite, x] = 255
        
    img_mask = Image.fromarray(mask)
    draw = ImageDraw.Draw(img_mask)
    draw.polygon(CABELO_ESQ, fill=255)
    draw.polygon(CABELO_DIR, fill=255)
    return np.array(img_mask)

def executar_fatiamento_anatomico():
    if not os.path.exists(BASE_IMAGEM):
        print(f"❌ ERRO: O arquivo base '{BASE_IMAGEM}' nao foi encontrado.")
        return

    os.makedirs(DIR_EXPRESSOES, exist_ok=True)
    os.makedirs(DIR_POSES, exist_ok=True)

    print("=" * 65)
    print("🚀 INICIANDO CORREÇÃO ANATÔMICA RESTRITA POR SILHUETA")
    print("=" * 65)

    # 1. Carrega o desenho e extrai o canal Alpha real (limpando o fundo preto)
    img_bruta = Image.open(BASE_IMAGEM).convert("RGB")
    w, h = img_bruta.size
    rgb_matriz = np.asarray(img_bruta)
    
    # Transparência real baseada na tinta (ignora o fundo preto da IA)
    alpha_real = np.where(rgb_matriz.max(axis=2) > 8, 255, 0).astype(np.uint8)

    # 2. Aplica as máscaras complementares de recorte anatômico
    mask_cabeca = gerar_mascara_cabeca(w, h)
    
    alpha_cabeca = (alpha_real.astype(np.uint16) * mask_cabeca.astype(np.uint16) // 255).astype(np.uint8)
    alpha_corpo = (alpha_real.astype(np.uint16) * (255 - mask_cabeca).astype(np.uint16) // 255).astype(np.uint8)

    img_cabeca_rgba = Image.fromarray(np.dstack((rgb_matriz, alpha_cabeca)), "RGBA")
    img_corpo_rgba = Image.fromarray(np.dstack((rgb_matriz, alpha_corpo)), "RGBA")

    # 3. Escalonamento Master Proporcional para Alta Resolução (1440x3200)
    escala = LARGURA_MASTER / w
    
    cabeca_redim = img_cabeca_rgba.resize((round(w * escala), round(h * escala)), Image.Resampling.LANCZOS)
    corpo_redim = img_corpo_rgba.resize((round(w * escala), round(h * escala)), Image.Resampling.LANCZOS)

    # 4. Centralização Cirúrgica no Canvas Transparente
    canvas_cabeca = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))
    canvas_corpo = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))

    # Centro real detectado (X=393) mapeia direto para o centro do Canvas (X=720)
    offset_x = (LARGURA_MASTER // 2) - round(393 * escala)

    canvas_cabeca.alpha_composite(cabeca_redim, (offset_x, 0))
    canvas_corpo.alpha_composite(corpo_redim, (offset_x, 0))

    # 5. SALVAMENTO EM RGBA REAL (Substituindo os arquivos antigos com defeito)
    caminho_cabeca = os.path.join(DIR_EXPRESSOES, "neutra_base.png")
    caminho_corpo = os.path.join(DIR_POSES, "pose_base_frente.png")

    canvas_cabeca.save(caminho_cabeca, "PNG")
    canvas_corpo.save(caminho_corpo, "PNG")

    ancora_y = round(480 * escala)  # Linha oficial de encaixe da base do pescoço
    print(f"✅ SUCESSO: Camadas anatômicas corrigidas salvas com RGBA!")
    print(f"👉 Cabeça intacta salva em: {caminho_cabeca}")
    print(f"👉 Corpo higienizado salvo em: {caminho_corpo}")
    print(f"📍 Âncora do Pescoço travada em Y = {ancora_y} px")
    print("=" * 65)

if __name__ == "__main__":
    executar_fatiamento_atomico()
