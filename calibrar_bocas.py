#!/usr/bin/env python3
import os, sqlite3
from PIL import Image

BASE_DIR = "/storage/emulated/0/PROJETO_TIRINHAS/personagens/sofia_sheslocker"
BOCAS_DIR = os.path.join(BASE_DIR, "bocas")
DB_PATH = os.path.join(BASE_DIR, "banco_sheslocker.db")

CENTRO_X_ALVO = 720
CENTRO_Y_ALVO_BOCA = 820
ALTURA_ALVO_BOCA = 90
LIMIAR_ALPHA = 10

def obter_bbox_conteudo(imagem):
    canal_alpha = imagem.split()[3]
    mascara = canal_alpha.point(lambda a: 255 if a > LIMIAR_ALPHA else 0)
    return mascara.getbbox()

def calcular_calibracao_boca(bbox):
    esquerda, topo, direita, base = bbox
    altura_conteudo = base - topo
    escala = ALTURA_ALVO_BOCA / altura_conteudo
    centro_x_escalado = ((esquerda + direita) / 2) * escala
    centro_y_escalado = ((topo + base) / 2) * escala
    offset_x = round(CENTRO_X_ALVO - centro_x_escalado)
    offset_y = round(CENTRO_Y_ALVO_BOCA - centro_y_escalado)
    return escala, offset_x, offset_y

conn = sqlite3.connect(DB_PATH)
arquivos = sorted(f for f in os.listdir(BOCAS_DIR) if f.endswith(".png"))
print(f"👄 {len(arquivos)} bocas\n")

for arq in arquivos:
    img = Image.open(os.path.join(BOCAS_DIR, arq)).convert("RGBA")
    bbox = obter_bbox_conteudo(img)
    if not bbox: continue
    escala, ox, oy = calcular_calibracao_boca(bbox)
    conn.execute("INSERT OR REPLACE INTO calibracao_bocas VALUES (?, ?, ?, ?, ?)", (arq, escala, ox, oy, str(bbox)))
    print(f"✅ {arq:<25} escala={escala:.3f}  offset=({ox:>4},{oy:>4})")

conn.commit()
conn.close()
print("\n✅ Calibrado!")
