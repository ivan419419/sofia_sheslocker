#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v3.0 – CALIBRADOR ANATÔMICO DE ROSTOS
Varre os pixels reais de traço (tinta) de cada expressão para achar o queixo,
calcula a escala e o offset exato para o encaixe humano e salva no SQLite.
"""
import os
import sqlite3
from PIL import Image

BASE_DIR = "/storage/emulated/0/PROJETO_TIRINHAS/personagens/sofia_sheslocker"
EXPR_DIR = os.path.join(BASE_DIR, "expressoes", "sem_fundo")
DB_PATH = os.path.join(BASE_DIR, "banco_sheslocker.db")

# A âncora sagrada do corpo que determinamos no Canvas 1440x3200
Y_PESCOCO_ALVO = 736
CENTRO_X_ALVO = 720
ESCALA_ROSTO_PADRAO = 0.65

def inicializar_banco():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS calibracao_expressoes (
            arquivo TEXT PRIMARY KEY,
            escala REAL,
            offset_x INTEGER,
            offset_y INTEGER
        )
    """)
    conn.commit()
    return conn

def medir_limites_reais(caminho_img):
    """Varre a imagem para encontrar os limites exatos da tinta (Alpha > 10)"""
    img = Image.open(caminho_img).convert("RGBA")
    w, h = img.size
    pix = img.load()
    
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            # Se o pixel tiver opacidade e for traço escuro, mapeia
            if pix[x, y][3] > 10 and pix[x, y][0] < 50:
                xs.append(x)
                ys.append(y)
                
    if not xs:
        return None
    return min(xs), max(xs), min(ys), max(ys)

def executar_calibracao():
    if not os.path.exists(EXPR_DIR):
        print(f"❌ Pasta de expressões não encontrada: {EXPR_DIR}")
        return

    conn = inicializar_banco()
    cur = conn.cursor()
    
    arquivos = sorted([f for f in os.listdir(EXPR_DIR) if f.endswith(".png")])
    print("=" * 70)
    print(f"🔍 MEDINDO E CALIBRANDO ANATOMIA DE {len(arquivos)} ROSTOS VIA PIXELS")
    print("=" * 70)

    for arq in arquivos:
        caminho = os.path.join(EXPR_DIR, arq)
        limites = medir_limites_reais(caminho)
        
        if limites is None:
            print(f"⚠️  {arq:<28} | Imagem vazia ou sem traços pretos. Pulando.")
            continue
            
        x_min, x_max, y_min, y_max = limites
        largura_real = x_max - x_min + 1
        altura_real = y_max - y_min + 1
        
        # O centro horizontal da cabeça baseado na tinta real
        centro_x_real = (x_min + x_max) // 2
        
        # Alinhamento anatômico: O queixo (y_max) deve se fundir na âncora (Y=736)
        # Calculamos os offsets necessários para compensar o corte da IA
        img_teste = Image.open(caminho)
        eh_escalado = int(img_teste.height * ESCALA_ROSTO_PADRAO)
        ew_escalado = int(img_teste.width * ESCALA_ROSTO_PADRAO)
        
        # Offset corretivo milimétrico baseado na silhueta
        offset_x = CENTRO_X_ALVO - int(centro_x_real * ESCALA_ROSTO_PADRAO)
        offset_y = Y_PESCOCO_ALVO - int(y_max * ESCALA_ROSTO_PADRAO)

        # Grava os dados corrigidos por visão computacional no banco
        cur.execute("""
            INSERT OR REPLACE INTO calibracao_expressoes (arquivo, escala, offset_x, offset_y)
            VALUES (?, ?, ?, ?)
        """, (arq, ESCALA_ROSTO_PADRAO, offset_x, offset_y))
        
        print(f"   {arq:<28} | Queixo Real: Y={y_max}px -> Cadastrado Offset: ({offset_x}, {offset_y})")

    conn.commit()
    conn.close()
    print("-" * 70)
    print("🎯 Sucesso! Banco de dados atualizado com a calibração anatômica real.")
    print("=" * 70)

if __name__ == "__main__":
    executar_calibracao()
