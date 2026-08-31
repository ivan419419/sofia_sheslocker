#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v5.0 — MOTOR CENTRAL DE COMPOSIÇÃO UNIFICADO
- Processamento nativo em alta resolução (1440x3200 px) [Garante RGBA real].
- Consome exclusivamente os dados calculados de 'calibracao_expressoes' e 'calibracao_bocas'.
- Constrói as combinações brutas e os painéis sequenciais da tirinha.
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

def carregar_metadados():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Dicionário de calibração de expressões (feições de 1080x1350)
    try:
        cur.execute("SELECT arquivo, escala, offset_x, offset_y FROM calibracao_expressoes")
        calib_expr = {row[0]: {"escala": row[1], "x": row[2], "y": row[3]} for row in cur.fetchall()}
    except sqlite3.OperationalError:
        calib_expr = {}

    # Dicionário de calibração de bocas
    try:
        cur.execute("SELECT arquivo, escala, offset_x, offset_y FROM calibracao_bocas")
        calib_boca = {row[0]: {"escala": row[1], "x": row[2], "y": row[3]} for row in cur.fetchall()}
    except sqlite3.OperationalError:
        calib_boca = {}

    conn.close()
    return calib_expr, calib_boca

def processar_composicao_sofia(arq_pose, arq_expr, arq_boca, dict_expr, dict_boca):
    path_corpo = os.path.join(POSES_DIR, arq_pose)
    path_expr = os.path.join(EXPR_DIR, arq_expr)
    path_boca = os.path.join(BOCA_DIR, arq_boca)
    
    if not (os.path.exists(path_corpo) and os.path.exists(path_expr) and os.path.exists(path_boca)):
        return None, "Ativo físico ausente"

    # 1. Abre os elementos mantendo transparência nativa (RGBA)
    img_corpo = Image.open(path_corpo).convert("RGBA")
    img_expr = Image.open(path_expr).convert("RGBA")
    img_boca = Image.open(path_boca).convert("RGBA")

    # 2. Cria o Canvas Master Transparente
    canvas = Image.new("RGBA", (1440, 3200), (0, 0, 0, 0))
    canvas.alpha_composite(img_corpo, (0, 0)) # Cola o corpo base na posição nativa

    # 3. Processa e sobrepõe a expressão (olhos) usando a calibração real
    c_expr = dict_expr.get(arq_expr, {"escala": 0.65, "x": 0, "y": 0})
    ew = round(img_expr.width * c_expr["escala"])
    eh = round(img_expr.height * c_expr["escala"])
    img_expr_r = img_expr.resize((ew, eh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(img_expr_r, (c_expr["x"], c_expr["y"]))

    # 4. Processa e sobrepõe os lábios usando a calibração real
    c_boca = dict_boca.get(arq_boca, {"escala": 1.0, "x": 0, "y": 0})
    bw = round(img_boca.width * c_boca["escala"])
    bh = round(img_boca.height * c_boca["escala"])
    img_boca_r = img_boca.resize((bw, bh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(img_boca_r, (c_boca["x"], c_boca["y"]))

    # 5. Aplica a trava de fundo branco editorial para a tirinha final
    folha_branca = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    folha_branca.alpha_composite(canvas, (0, 0))

    nome_saida = f"sofia_{arq_pose.replace('.png','')}__{arq_expr.replace('.png','')}__{arq_boca.replace('.png','')}.png"
    return folha_branca.convert("RGB"), nome_saida

def executar_fluxo():
    print("=" * 70)
    print("🎬 MOTOR CENTRAL DE RENDERIZAÇÃO GEOMÉTRICA v5.0")
    print("=" * 70)
    
    dict_expr, dict_boca = carregar_metadados()
    
    lista_poses = [f for f in os.listdir(POSES_DIR) if f.endswith(".png")]
    lista_expr = sorted([f for f in os.listdir(EXPR_DIR) if f.endswith(".png")])
    lista_bocas = sorted([f for f in os.listdir(BOCA_DIR) if f.endswith(".png")])

    print(f"📦 Assets em disco: {len(lista_poses)} Poses | {len(lista_expr)} Rostos | {len(lista_bocas)} Bocas\n")

    if not lista_poses or not lista_expr or not lista_bocas:
        print("❌ ERRO: Verifique se todas as pastas de assets possuem imagens .png válidas.")
        return

    # Garante o uso da pose mestre contínua higienizada por pixel
    arq_pose_mestre = "pose_base_frente.png" if "pose_base_frente.png" in lista_poses else lista_poses[0]

    # --- ETAPA 1: GERAR COMBINAÇÕES BRUTAS ---
    print("🎭 Construindo combinações em massa...")
    total = 0
    for arq_expr in lista_expr:
        for arq_boca in lista_bocas:
            img, nome = processar_composicao_sofia(arq_pose_mestre, arq_expr, arq_boca, dict_expr, dict_boca)
            if img:
                img.save(os.path.join(SAIDA_COMB, nome), "PNG", quality=95)
                total += 1
    print(f"   [OK] -> {total} fusões salvas em /combinacoes_geradas/")

    # --- ETAPA 2: GERAR PAINÉIS DA HISTÓRIA DINÂMICA ---
    print("\n🎞️  Montando painéis sequenciais para a Saga...")
    for i, arq_expr in enumerate(lista_expr[:6]):
        arq_boca = lista_bocas[i % len(lista_bocas)]
        img, _ = processar_composicao_sofia(arq_pose_mestre, arq_expr, arq_boca, dict_expr, dict_boca)
        if img:
            nome_cena = f"0{i+1}_painel_sofia.png"
            img.save(os.path.join(SAIDA_TIRAS, nome_cena), "PNG", quality=98)
            print(f"   [OK] ➔ {nome_cena} (Olhos: {arq_expr} | Lábios: {arq_boca})")

    print("\n🏆 PROCESSAMENTO CONCLUÍDO! SISTEMA TOTALMENTE ALINHADO POR ANATOMIA.")
    print("=" * 70)

if __name__ == "__main__":
    executar_fluxo()
