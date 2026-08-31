#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v4.5 – CALIBRADOR ANATÔMICO DE EXPRESSÕES
Varre os pixels reais de traço de cada feição de 1080x1350 px,
calcula os offsets corretivos e atualiza a tabela no banco SQLite.
"""
import os
import sqlite3
from PIL import Image

BASE_DIR = "/storage/emulated/0/PROJETO_TIRINHAS/personagens/sofia_sheslocker"
EXPR_DIR = os.path.join(BASE_DIR, "expressoes", "sem_fundo")
DB_PATH = os.path.join(BASE_DIR, "banco_sheslocker.db")

# Referências rígidas baseadas na pose mestre (1440x3200 px)
CENTRO_X_ALVO = 720
Y_OLHOS_ALVO = 640  # Linha oficial dos olhos do projeto original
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

def medir_centro_olhos(caminho_img):
    """Mapeia os pixels de traço para achar o centro exato da feição gerada."""
    img = Image.open(caminho_img).convert("RGBA")
    w, h = img.size
    pix = img.load()
    
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            # Se for traço visível (Alpha > 10 e pixel escuro)
            if pix[x, y][3] > 10 and pix[x, y][0] < 50:
                xs.append(x)
                ys.append(y)
                
    if not xs:
        return None
    
    # Centro real da feição baseado na caixa envolvente (Bounding Box)
    centro_x = (min(xs) + max(xs)) // 2
    centro_y = (min(ys) + max(ys)) // 2
    return centro_x, centro_y

def executar():
    if not os.path.exists(EXPR_DIR):
        print(f"❌ Pasta de expressões não encontrada: {EXPR_DIR}")
        return

    conn = inicializar_banco()
    cur = conn.cursor()
    
    arquivos = sorted([f for f in os.listdir(EXPR_DIR) if f.endswith(".png")])
    print("=" * 70)
    print(f"🔍 CALIBRANDO CENTRO DOS OLHOS DE {len(arquivos)} ARQUIVOS DE FEÇÃO")
    print("=" * 70)

    for arq in arquivos:
        caminho = os.path.join(EXPR_DIR, arq)
        coordenadas = medir_centro_olhos(caminho)
        
        if coordenadas is None:
            print(f"⚠️  {arq:<25} | Sem traços detectados. Pulando.")
            continue
            
        cx_real, cy_real = coordenadas
        
        # O centro dos olhos escalado deve cravar exatamente em (720, 640) do Canvas Mestre
        offset_x = CENTRO_X_ALVO - round(cx_real * ESCALA_ROSTO_PADRAO)
        offset_y = Y_OLHOS_ALVO - round(cy_real * ESCALA_ROSTO_PADRAO)

        cur.execute("""
            INSERT OR REPLACE INTO calibracao_expressoes (arquivo, escala, offset_x, offset_y)
            VALUES (?, ?, ?, ?)
        """, (arq, ESCALA_ROSTO_PADRAO, offset_x, offset_y))
        
        print(f"   {arq:<25} | Centro Original: ({cx_real},{cy_real}) -> Offset: ({offset_x}, {offset_y})")

    conn.commit()
    conn.close()
    print("-" * 70)
    print("🎯 Calibração de expressões gravada no SQLite com sucesso!")
    print("=" * 70)

if __name__ == "__main__":
    executar()
