#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v2.5 – GERADOR DE POSE MESTRE
Abre a imagem original, remove o topo na região do pescoço de forma suave,
redimensiona para 1440x3200 px e salva na pasta /poses/.
"""
import os
from PIL import Image

BASE_IMAGEM = "personagem_base_rgba_limpa.png"
DIR_POSES = "poses"
LARGURA_MASTER = 1440
ALTURA_MASTER = 3200

# Ponto de transição anatômica do pescoço na imagem original (841x1870)
Y_CENTRO_PESCOCO = 425
ZONA_SUAVE = 28

def executar():
    if not os.path.exists(BASE_IMAGEM):
        print(f"❌ ERRO: O arquivo mestre '{BASE_IMAGEM}' não foi encontrado.")
        return

    os.makedirs(DIR_POSES, exist_ok=True)
    print("=" * 65)
    print("🧍 CONFIGURANDO POSE ANATÔMICA MESTRE (RGBA REAL)")
    print("=" * 65)

    # 1. Abre a imagem original garantindo RGBA (Transparência ativa)
    img = Image.open(BASE_IMAGEM).convert("RGBA")
    w, h = img.size
    
    # Cria uma cópia para dissolver a cabeça e manter só o corpo
    img_corpo = img.copy()
    pix = img_corpo.load()

    # 2. Varredura por pixel para suavizar a emenda e apagar a cabeça
    for y in range(h):
        if y < Y_CENTRO_PESCOCO - ZONA_SUAVE:
            for x in range(w):
                pix[x, y] = (0, 0, 0, 0)  # Transparente absoluto
        elif y < Y_CENTRO_PESCOCO:
            fator = (y - (Y_CENTRO_PESCOCO - ZONA_SUAVE)) / ZONA_SUAVE
            for x in range(w):
                r, g, b, a = pix[x, y]
                pix[x, y] = (r, g, b, int(a * fator))

    # 3. Redimensionamento Lanczos proporcional (841 -> 1440)
    escala = LARGURA_MASTER / w
    w_novo = round(w * escala)
    h_novo = round(h * escala)
    corpo_redim = img_corpo.resize((w_novo, h_novo), Image.Resampling.LANCZOS)

    # 4. Centralização no Canvas 1440x3200
    canvas_corpo = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))
    offset_x = (LARGURA_MASTER // 2) - round(393 * escala)  # Mapeia o centro X=393 para X=720
    
    canvas_corpo.alpha_composite(corpo_redim, (offset_x, 0))

    # 5. Salva na pasta oficial de poses
    caminho_saida = os.path.join(DIR_POSES, "pose_base_frente.png")
    canvas_corpo.save(caminho_saida, "PNG")

    print(f"✅ SUCESSO: Pose mestre gerada e salva com transparência!")
    print(f"👉 Destino: {caminho_saida} ({LARGURA_MASTER}x{ALTURA_MASTER})")
    print("=" * 65)

if __name__ == "__main__":
    executar()
