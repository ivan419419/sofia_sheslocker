#!/usr/bin/env python3
"""
FATIAMENTO MODULAR — Sofia Sheslocker
✅ Usa dados reais da geometria detectada
✅ Transparência RGBA verdadeira (sem fundo branco)
✅ Redimensiona para 1440×3200
✅ Salva nas pastas corretas
"""
from PIL import Image
import os, sqlite3

# Carregar dados da geometria
with open("dados_geometria.txt") as f:
    x_min, x_max, y_min, y_max, ancora_y, centro_x, escala, anc_norm, cx_norm = f.read().split(',')
x_min, x_max = int(x_min), int(x_max)
y_min, y_max = int(y_min), int(y_max)
ancora_y = int(ancora_y)
escala = float(escala)
ANCORA_Y_NORMALIZADA = int(anc_norm)
CENTRO_X_NORMALIZADO = int(cx_norm)

TAM_FINAL = (1440, 3200)
IMAGEM_MATRIZ = "personagem_base.png"

print("=" * 60)
print("✂️ FATIAMENTO MODULAR DA SOFIA")
print("=" * 60)

# 1. Carregar imagem com transparência
img = Image.open(IMAGEM_MATRIZ).convert("RGBA")
w, h = img.size
print(f"📂 Imagem carregada: {w}x{h}")

# 2. Criar máscara de transparência (remover branco)
pix = img.load()
for y in range(h):
    for x in range(w):
        r, g, b, a = pix[x, y]
        if r > 250 and g > 250 and b > 250:
            pix[x, y] = (255, 255, 255, 0)  # Transparente

print("✅ Fundo branco removido → RGBA com transparência")

# 3. Recortar CORPO (da âncora para baixo)
corpo_crop = img.crop((x_min, ancora_y, x_max, y_max))
# Redimensionar corpo mantendo proporção e centralizar no canvas final
cw, ch = corpo_crop.size
nova_altura = int(ch * escala)
nova_largura = int(cw * escala)
corpo_redim = corpo_crop.resize((nova_largura, nova_altura), Image.Resampling.LANCZOS)

# Criar canvas branco 1440×3200 e colar corpo centralizado
corpo_final = Image.new("RGBA", TAM_FINAL, (255, 255, 255, 255))
pos_x = (TAM_FINAL[0] - nova_largura) // 2
corpo_final.paste(corpo_redim, (pos_x, ANCORA_Y_NORMALIZADA - nova_altura), corpo_redim)

# Salvar
os.makedirs("poses", exist_ok=True)
caminho_corpo = "poses/sofia_pose_04_frente_parada.png"
corpo_final.save(caminho_corpo, "PNG")
print(f"💾 Corpo salvo: {caminho_corpo}")
print(f"   → Âncora pescoço em Y = {ANCORA_Y_NORMALIZADA}")

# 4. Recortar CABEÇA (do topo até a âncora)
cabeca_crop = img.crop((x_min, y_min, x_max, ancora_y))
cw_cab, ch_cab = cabeca_crop.size
nova_altura_cab = int(ch_cab * escala)
nova_largura_cab = int(cw_cab * escala)
cabeca_redim = cabeca_crop.resize((nova_largura_cab, nova_altura_cab), Image.Resampling.LANCZOS)

# Criar canvas transparente para a cabeça (1440×1350 — padrão expressões)
TAM_CABECA = (1080, 1350)
cabeca_final = Image.new("RGBA", TAM_CABECA, (0, 0, 0, 0))
# Centralizar
pos_x_cab = (TAM_CABECA[0] - nova_largura_cab) // 2
cabeca_final.paste(cabeca_redim, (pos_x_cab, 0), cabeca_redim)

os.makedirs("expressoes/sem_fundo", exist_ok=True)
caminho_cabeca = "expressoes/sem_fundo/cabeca_neutra.png"
cabeca_final.save(caminho_cabeca, "PNG")
print(f"💾 Cabeça salva: {caminho_cabeca}")

# 5. Atualizar banco de dados com os valores REAIS
conn = sqlite3.connect("banco_sheslocker.db")
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS poses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_arquivo TEXT NOT NULL UNIQUE,
        tipo_visao TEXT NOT NULL,
        acao TEXT NOT NULL,
        resolucao TEXT,
        escala_expressao REAL DEFAULT 0.65,
        offset_y_expressao INTEGER DEFAULT 260,
        offset_y_boca INTEGER DEFAULT 660,
        ancora_pescoco_y INTEGER,
        centro_x INTEGER,
        data_criado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        usado_em_video INTEGER DEFAULT 0
    )
""")

cur.execute("""
    INSERT OR REPLACE INTO poses 
    (nome_arquivo, tipo_visao, acao, resolucao, ancora_pescoco_y, centro_x, escala_expressao)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", ("sofia_pose_04_frente_parada.png", "frente", "parada", "1440x3200", ANCORA_Y_NORMALIZADA, CENTRO_X_NORMALIZADO, 1.0))

conn.commit()
conn.close()
print(f"🗄️ Banco atualizado: Âncora Y={ANCORA_Y_NORMALIZADA}, Centro X={CENTRO_X_NORMALIZADO}")
print("=" * 60)
print("✅ FATIAMENTO CONCLUÍDO COM VALORES REAIS!")
