#!/usr/bin/env python3
"""
MOTOR CENTRAL DE COMPOSIÇÃO – SOFIA SHESLOCKER v6.2
- Processamento nativo em alta resolução (1440x3200 px).
- Varredura e mapeamento dinâmico e inteligente de ativos físicos.
- Fallback automático para evitar quebras por nomes de arquivos legados.
"""
import os
import sqlite3
from PIL import Image

BASE = "/storage/emulated/0/PROJETO_TIRINHAS/personagens/sofia_sheslocker"
POSES_DIR = os.path.join(BASE, "poses")
EXPR_DIR = os.path.join(BASE, "expressoes", "sem_fundo")
BOCA_DIR = os.path.join(BASE, "bocas")
SAIDA_COMB = os.path.join(BASE, "combinacoes_geradas")
SAIDA_TIRAS = os.path.join(BASE, "tiras")
DB_PATH = os.path.join(BASE, "banco_sheslocker.db")

os.makedirs(SAIDA_COMB, exist_ok=True)
os.makedirs(SAIDA_TIRAS, exist_ok=True)

# 1. CARREGAMENTO DOS METADADOS DO BANCO DE DADOS
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

try:
    cur.execute("SELECT nome_arquivo, offset_compensar FROM expressoes")
    compensacao_expr = {row[0]: row[1] or 0 for row in cur.fetchall()}
except Exception:
    compensacao_expr = {}

try:
    cur.execute("SELECT arquivo, escala, offset_x, offset_y FROM calibracao_bocas")
    calib_boca = {row[0]: {"escala": row[1], "x": row[2], "y": row[3]} for row in cur.fetchall()}
except Exception:
    calib_boca = {}

try:
    cur.execute("SELECT nome_arquivo, escala_expressao, offset_y_expressao, ancora_pescoco_y, centro_x FROM poses")
    poses = {row[0]: {"escala_rosto": row[1] or 0.65, "offset_y_base": row[2] or 260, "ancora_y": row[3] or 1118, "centro_x": row[4] or 720} for row in cur.fetchall()}
except Exception:
    poses = {}

conn.close()

# Varredura dos arquivos físicos reais presentes nas pastas
expressoes = sorted([f for f in os.listdir(EXPR_DIR) if f.endswith(".png")])
bocas = sorted([f for f in os.listdir(BOCA_DIR) if f.endswith(".png")])

print(f"📐 Poses no banco: {len(poses)}")
print(f"📂 Arquivos físicos encontrados: {len(expressoes)} rostos | {len(bocas)} bocas.\n")

def montar_pose_anatomica(arq_pose, arq_expr, arq_boca):
    caminho_corpo = os.path.join(POSES_DIR, arq_pose)
    caminho_expr = os.path.join(EXPR_DIR, arq_expr)
    caminho_boca = os.path.join(BOCA_DIR, arq_boca)
    
    if not os.path.exists(caminho_corpo) or not os.path.exists(caminho_expr) or not os.path.exists(caminho_boca):
        return None, "Arquivo ausente"

    # Carrega os assets com transparência nativa (RGBA)
    corpo_img = Image.open(caminho_corpo).convert("RGBA")
    expr_img = Image.open(caminho_expr).convert("RGBA")
    boca_img = Image.open(caminho_boca).convert("RGBA")

    # Canvas mestre (Nativo da pose ou Master 1440x3200)
    canvas_final = Image.new("RGBA", corpo_img.size, (0, 0, 0, 0))
    canvas_final.alpha_composite(corpo_img, (0, 0))

    # Fallback de parâmetros caso a pose não esteja no banco
    calib = poses.get(arq_pose, {"escala_rosto": 0.65, "ancora_y": 736, "centro_x": 720})

    # Escalonamento proporcional do rosto
    ew = int(expr_img.width * calib["escala_rosto"])
    eh = int(expr_img.height * calib["escala_rosto"])
    expr_r = expr_img.resize((ew, eh), Image.Resampling.LANCZOS)

    comp = compensacao_expr.get(arq_expr, 0)
    
    # Se o Canvas já for o master (1440x3200), centraliza na marra na âncora certa (Y=736)
    if corpo_img.size == (1440, 3200):
        y_rosto = 736 - (eh // 2) + comp
        x_rosto = 720 - (ew // 2)
    else:
        y_rosto = calib["ancora_y"] - (eh // 2) + comp
        x_rosto = calib["centro_x"] - (ew // 2)
    
    canvas_final.alpha_composite(expr_r, (x_rosto, int(y_rosto)))

    # Escalonamento e fusão inteligente da boca
    if arq_boca in calib_boca:
        cb = calib_boca[arq_boca]
        bw = int(boca_img.width * cb["escala"])
        bh = int(boca_img.height * cb["escala"])
        boca_r = boca_img.resize((bw, bh), Image.Resampling.LANCZOS)
        x_boca, y_boca = cb["x"], cb["y"] + comp
    else:
        bw = int(boca_img.width * calib["escala_rosto"])
        bh = int(boca_img.height * calib["escala_rosto"])
        boca_r = boca_img.resize((bw, bh), Image.Resampling.LANCZOS)
        x_boca = x_rosto + (ew // 2) - (bw // 2)
        y_boca = y_rosto + int(eh * 0.65)

    canvas_final.alpha_composite(boca_r, (x_boca, int(y_boca)))

    # Transforma o fundo transparente em folha branca de quadrinho
    folha_branca = Image.new("RGBA", canvas_final.size, (255, 255, 255, 255))
    folha_branca.alpha_composite(canvas_final, (0, 0))

    nome_saida = f"{arq_pose.replace('.png','')}__{arq_expr.replace('.png','')}__{arq_boca.replace('.png','')}.png"
    return folha_branca.convert("RGB"), nome_saida

# 2. SELEÇÃO DA POSE MESTRE
lista_poses = [f for f in os.listdir(POSES_DIR) if f.endswith(".png")]
if not lista_poses:
    print("❌ ERRO: Nenhuma pose .png encontrada em /poses/")
    exit()
arq_pose_mestre = "pose_base_frente.png" if "pose_base_frente.png" in lista_poses else lista_poses[0]

# 3. GERAÇÃO EM MASSA DAS COMBINAÇÕES REAIS
print("🚀 GERANDO COMBINAÇÕES BRUTAS CONTÍNUAS...")
total = 0
for arq_expr in expressoes:
    for arq_boca in bocas:
        img, nome = montar_pose_anatomica(arq_pose_mestre, arq_expr, arq_boca)
        if img:
            img.save(os.path.join(SAIDA_COMB, nome), "PNG", quality=95)
            total += 1
print(f"🎉 Sucesso: {total} combinações salvas em /combinacoes_geradas/\n")

# 4. MONTAGEM AUTOMÁTICA DA SAGA SEQUENCIAL (Baseada no que existe no disco)
print("🎬 PRODUZINDO PAINÉIS DA SAGA DINÂMICA...")
for i, arq_expr in enumerate(expressoes[:6]):
    # Distribui as bocas disponíveis entre os painéis de forma segura
    arq_boca = bocas[i % len(bocas)] if bocas else None
    if arq_boca:
        img, _ = montar_pose_anatomica(arq_pose_mestre, arq_expr, arq_boca)
        if img:
            nome_cena = f"0{i+1}_painel_sofia"
            img.save(os.path.join(SAIDA_TIRAS, f"{nome_cena}.png"), "PNG", quality=98)
            print(f"   [OK] -> {nome_cena}.png (Rosto: {arq_expr} | Boca: {arq_boca})")

print("\n🏆 COMPOSIÇÃO CONCLUÍDA EM PROPORÇÃO ORGÂNICA!")
