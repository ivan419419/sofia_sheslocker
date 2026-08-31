#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v1.0 — ETAPA 3: TESTADOR DE ENCAIXE ANATÔMICO (CORRIGIDO)
Garante a criação de tabelas e faz a fusão no eixo master 1440x3200 px 
usando transparência nativa (RGBA) para validar a junção orgânica do pescoço.
"""

import os
import sqlite3
from PIL import Image

DB_PATH = "banco_sheslocker.db"
ARQ_POSE = "pose_base_frente.png"
ARQ_EXPR = "neutra_base.png"
SAIDA_TESTE = "teste_fusao_anatomica.png"

def inicializar_e_blindar_banco(conn):
    """🛡️ Cria as tabelas caso nao existam e insere os dados mestres do recomeco."""
    cur = conn.cursor()
    
    # Cria a tabela de poses se estiver faltando
    cur.execute("""
        CREATE TABLE IF NOT EXISTS poses (
            nome_arquivo TEXT PRIMARY KEY,
            tipo_visao TEXT,
            acao TEXT,
            resolucao TEXT,
            ancora_pescoco_y INTEGER,
            centro_x INTEGER
        )
    """)
    
    # Cria a tabela de calibração de expressões se estiver faltando
    cur.execute("""
        CREATE TABLE IF NOT EXISTS calibracao_expressoes (
            arquivo TEXT PRIMARY KEY,
            escala REAL,
            offset_x INTEGER,
            offset_y INTEGER
        )
    """)
    
    # Injeta a nossa pose minimalista mestre com a âncora Y=736 calculada
    cur.execute("""
        INSERT OR REPLACE INTO poses (
            nome_arquivo, tipo_visao, acao, resolucao, ancora_pescoco_y, centro_x
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, ('pose_base_frente.png', 'frente', 'parada_minimalista', '1440x3200', 736, 720))
    
    # Injeta a calibração do rosto neutro mestre
    cur.execute("""
        INSERT OR REPLACE INTO calibracao_expressoes (
            arquivo, escala, offset_x, offset_y
        ) VALUES (?, ?, ?, ?)
    """, ('neutra_base.png', 1.0, 0, 0))
    
    conn.commit()

def testar_fusao():
    print("=" * 65)
    print("🔬 COMPOSITOR ANATÔMICO PILOTO — FUSÃO DE CAMADAS RGBA")
    print("=" * 65)
    print("⏳ Conectando ao banco SQLite e verificando tabelas...")

    # Conecta ao banco (se não existir, o SQLite cria um limpo automaticamente)
    conn = sqlite3.connect(DB_PATH)
    
    # Roda a nossa trava protetora para garantir o schema correto
    inicializar_e_blindar_banco(conn)
    
    cur = conn.cursor()
    
    # Agora a leitura é 100% segura contra OperationalError
    cur.execute("SELECT ancora_pescoco_y, centro_x FROM poses WHERE nome_arquivo = ?", (ARQ_POSE,))
    ancora_y, centro_x = cur.fetchone()
    
    cur.execute("SELECT escala, offset_x, offset_y FROM calibracao_expressoes WHERE arquivo = ?", (ARQ_EXPR,))
    escala, expr_offset_x, expr_offset_y = cur.fetchone()
    
    conn.close()

    caminho_pose = os.path.join("poses", ARQ_POSE)
    caminho_expr = os.path.join("expressoes", ARQ_EXPR)

    if not os.path.exists(caminho_pose) or not os.path.exists(caminho_expr):
        print("❌ ERRO: Verifique se as imagens existem em 'poses/' e 'expressoes/'.")
        print(f"   Procurando por: {caminho_pose}")
        print(f"   Procurando por: {caminho_expr}")
        return

    print(f"📍 Âncora do Banco carregada com seguranca: Y = {ancora_y} px")
    print("⏳ Carregando assets e sobrepondo contornos pixel a pixel...")

    # 2. Abre os assets em modo RGBA real (transparência pura)
    img_pose = Image.open(caminho_pose).convert("RGBA")
    img_expr = Image.open(caminho_expr).convert("RGBA")

    # 3. Cria o Canvas Final (Fundo branco opaco para a folha mestre de quadrinhos)
    canvas_final = Image.new("RGBA", (1440, 3200), (255, 255, 255, 255))

    # 4. Fusão das camadas respeitando a silhueta orgânica através do canal Alpha
    canvas_final.alpha_composite(img_pose, (0, 0))
    canvas_final.alpha_composite(img_expr, (expr_offset_x, expr_offset_y))

    # 5. Salva a versão final combinada
    canvas_final.convert("RGB").save(SAIDA_TESTE, "PNG", quality=98)

    print("-" * 65)
    print(f"🎉 SUCESSO! Tirinha piloto gerada com encaixe organico total.")
    print(f"🖼️  Arquivo pronto para ver na galeria: '{SAIDA_TESTE}'")
    print("=" * 65)

if __name__ == "__main__":
    testar_fusao()
