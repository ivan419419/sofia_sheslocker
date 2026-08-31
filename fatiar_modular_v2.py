#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v1.0 — ETAPA 2: FATIADOR E CENTRALIZADOR ANATÔMICO
Pega o arquivo RGBA limpo, calcula a escala matemática para 1440x3200
e separa a cabeça e o corpo preservando o canal Alpha de transparência.
"""

import os
from PIL import Image

IMAGEM_LIMPA = "personagem_base_rgba_limpa.png"
DIR_EXPRESSOES = "expressoes"
DIR_POSES = "poses"

# Resolução oficial master do projeto
LARGURA_MASTER = 1440
ALTURA_MASTER = 3200

# Linha de corte do pescoço estimada no arquivo original (841x1870)
Y_CORTE_ORIGINAL = 430 
MARGEM_SOBREPOSICAO = 15 # Pixels para evitar buracos na emenda do pescoço

def executar_fatiamento():
    if not os.path.exists(IMAGEM_LIMPA):
        print(f"❌ ERRO: Execute o 'analisar_base_v2.py' primeiro. '{IMAGEM_LIMPA}' nao encontrado.")
        return

    os.makedirs(DIR_EXPRESSOES, exist_ok=True)
    os.makedirs(DIR_POSES, exist_ok=True)

    print("=" * 65)
    print("📐 EXECUTANDO FUSAO GEOMETRICA PARA CANVAS MASTER 1440x3200")
    print("=" * 65)

    # Carrega a imagem com transparência real tratada no Passo 1
    img = Image.open(IMAGEM_LIMPA).convert("RGBA")
    w, h = img.size

    # 1. Definição dos blocos de corte (Sub-retângulos de silhueta)
    # Cabeça: Do topo até a linha do pescoço + margem de segurança
    cabeca_crop = img.crop((0, 0, w, Y_CORTE_ORIGINAL + MARGEM_SOBREPOSICAO))
    
    # Corpo: Da linha do pescoço até a base dos pés
    corpo_crop = img.crop((0, Y_CORTE_ORIGINAL, w, h))

    # 2. Cálculo da escala mestre proporcional baseada na largura (841 -> 1440)
    escala = LARGURA_MASTER / w
    print(f"📈 Fator de Escala Proporcional: {escala:.4f}x")

    # Redimensiona os sub-assets mantendo a suavização Lanczos de alta qualidade
    cabeca_redim = cabeca_crop.resize(
        (round(cabeca_crop.width * escala), round(cabeca_crop.height * escala)), 
        Image.Resampling.LANCZOS
    )
    corpo_redim = corpo_crop.resize(
        (round(corpo_crop.width * escala), round(corpo_crop.height * escala)), 
        Image.Resampling.LANCZOS
    )

    # 3. Criação dos Canvas Master 1440x3200 Transparentes (RGBA)
    canvas_cabeca = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))
    canvas_corpo = Image.new("RGBA", (LARGURA_MASTER, ALTURA_MASTER), (0, 0, 0, 0))

    # Centralização Horizontal Absoluta baseada no Centro Real (X=393)
    # Centro antigo (393) escalado deve bater exatamente no centro novo (720)
    centro_antigo_escalado = round(393 * escala)
    offset_x_centralizado = (LARGURA_MASTER // 2) - centro_antigo_escalado

    # Posicionamento vertical matemático no novo Canvas
    y_corpo_master = round(Y_CORTE_ORIGINAL * escala)

    # 4. Composição final nos Canvas Master usando Alpha Composite nativo
    canvas_cabeca.alpha_composite(cabeca_redim, (offset_x_centralizado, 0))
    canvas_corpo.alpha_composite(corpo_redim, (offset_x_centralizado, y_corpo_master))

    # 5. Salvamento dos Assets Modulares com RGBA ATIVO (Sem converter para RGB!)
    caminho_cabeca = os.path.join(DIR_EXPRESSOES, "neutra_base.png")
    caminho_corpo = os.path.join(DIR_POSES, "pose_base_frente.png")

    canvas_cabeca.save(caminho_cabeca, "PNG")
    canvas_corpo.save(caminho_corpo, "PNG")

    print("-" * 65)
    print(f"✅ CABEÇA MODULAR GERADA : {caminho_cabeca} ({LARGURA_MASTER}x{ALTURA_MASTER})")
    print(f"✅ CORPO MODULAR GERADO  : {caminho_corpo} ({LARGURA_MASTER}x{ALTURA_MASTER})")
    print(f"📍 Âncora do Pescoço Fixo: Y = {y_corpo_master} px no Canvas Final")
    print("=" * 65)

if __name__ == "__main__":
    executar_fatiamento()

