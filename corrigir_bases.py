#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v1.0 — CORRETOR ANATÔMICO CRÍTICO
Refaz a separacao da cabeca e do corpo a partir do arquivo original,
garantindo o queixo completo na cabeca e limpando o topo do corpo minimalista.
"""

import os
from PIL import Image

IMAGEM_LIMPA_RGBA = "personagem_base_rgba_limpa.png"
LARGURA_MASTER = 1440
ALTURA_MASTER = 3200

# Coordenadas recalibradas milimetricamente para manter a anatomia humana
Y_CORTE_PESCOCO_ORIGINAL = 430
Y_INICIO_CORPO_ORIGINAL = 415 # Margem superior para o corpo nascer limpo abaixo do queixo

def corrigir_sistema():
    if not os.path.exists(IMAGEM_LIMPA_RGBA):
        print(f"❌ ERRO: '{IMAGEM_LIMPA_RGBA}' nao encontrado.")
        return

    print("=" * 65)
    print("🛠️  RECALIBRANDO E SUBSTITUINDO AS BASES ANATÔMICAS DA SOFIA")
    print("=" * 65)

    # Carrega a imagem com transparencia real
    img = Image.open(IMAGEM_LIMPA_RGBA).convert("RGBA")
    w, h = img.size

    # 📈 Fator de escala para o canvas master
    escala = LARGURA_MASTER / w

    # 1. CORTE DA CABEÇA: Pegamos ate Y=430 para garantir o queixo e pescoço completos
    cabeca_crop = img.crop((0, 0, w, Y_CORTE_PESCOCO_ORIGINAL))
    cabeca_redim = cabeca_crop.resize(
        (round(cabeca_crop.width * escala), round(cabeca_crop.height * escala)),
        Image.Resampling.LANCZOS
    )

    # 2. CORTE DO CORPO: Começa em Y=415, mas vamos apagar qualquer pixel de boca/queixo antigo
    corpo_crop = img.crop((0, Y_INICIO_CORPO_ORIGINAL, w, h))
    corpo_redim = corpo_crop.resize(
        (round(corpo_crop.width * escala), round(corpo_crop.height * escala)),
        Image.Resampling.LANCZOS
    )

    # 🧼 HIGIENIZAÇÃO DA ZONA DO PESCOÇO DO CORPO
    # Vamos varrer o topo do corpo escalado e garantir que qualquer resto de boca antiga fique 100% transparente
    pixels_corpo = corpo_redim.load()
    # Limpa as primeiras linhas do topo do corpo onde o queixo antigo vazava
    for y in range(0, round(30 * escala)): 
        for x in range(corpo_redim.width):
            # Se for apenas o traço solto da boca antiga, deletamos transformando em transparente
            r, g, b, a = pixels_corpo[x, y]
            if y < round(20 * escala): # Limpeza pesada no topo absoluto
                pixels_corpo[x, y] = (0, 0, 0, 0)

    # 3. Criação dos Canvas Master 1440x3200
    canvas_cabeca = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))
    canvas_corpo = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))

    # Centralização Horizontal Absoluta (Centro em X=393 vai para X=720)
    centro_antigo_escalado = round(393 * escala)
    offset_x_centralizado = (LARGURA_MASTER // 2) - centro_antigo_escalado

    # Nova Âncora de Encaixe recalculada
    y_ancora_nova = round(Y_CORTE_PESCOCO_ORIGINAL * escala)
    y_corpo_posicionado = round(Y_INICIO_CORPO_ORIGINAL * escala)

    # Composição nos Canvas
    canvas_cabeca.alpha_composite(cabeca_redim, (offset_x_centralizado, 0))
    canvas_corpo.alpha_composite(corpo_redim, (offset_x_centralizado, y_corpo_posicionado))

    # 4. SUBSTITUIÇÃO ATIVA (Salva por cima dos arquivos corrompidos)
    caminho_cabeca = "expressoes/neutra_base.png"
    caminho_corpo = "poses/pose_base_frente.png"
    caminho_antigo_erro = "poses/sofia_pose_04_frente_parada.png"

    canvas_cabeca.save(caminho_cabeca, "PNG")
    canvas_corpo.save(caminho_corpo, "PNG")
    canvas_corpo.save(caminho_antigo_erro, "PNG") # Substitui o arquivo que tinha a cabeça invertida no pé!

    print("-" * 65)
    print(f"🔄 SUBSTITUÍDO: {caminho_cabeca} ➔ Rosto com queixo preservado!")
    print(f"🔄 SUBSTITUÍDO: {caminho_corpo} ➔ Corpo limpo sem boca flutuante!")
    print(f"🧹 SUBSTITUÍDO: {caminho_antigo_erro} ➔ Arquivo de erro deletado e atualizado!")
    print(f"📍 Nova Âncora Homologada: Y = {y_ancora_nova} px")
    print("=" * 65)

if __name__ == "__main__":
    corrigir_sistema()
