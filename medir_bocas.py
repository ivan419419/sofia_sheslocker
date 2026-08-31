#!/usr/bin/env python3
"""
MEDIDOR DE CALIBRAÇÃO — BOCAS (Sofia Sheslocker)

Mesma ideia do medir_expressoes.py: mede o conteúdo real de cada
arquivo de boca e calcula escala/offset individuais — em vez do
canvas.paste(img_boca, (0, 0)) fixo que estava causando a boca
"flutuante" desconectada do rosto.

Diferença em relação às expressões: a boca é alinhada pelo CENTRO
(não pela base/queixo), porque a especificação do projeto é
"centro dos lábios em Y=820".

IMPORTANTE: ALTURA_ALVO_BOCA abaixo é um valor de partida. Depois de
rodar, gere um painel de teste e AJUSTE esse número visualmente até
o tamanho da boca ficar proporcional ao rosto — não existe uma
medida "oficial" travada como havia para a cabeça (656px).

Resultado salvo na tabela 'calibracao_bocas' do banco SQLite.
"""

import os
import sqlite3
from typing import Tuple
from PIL import Image

# ============================================================
# CONFIGURAÇÃO
# ============================================================

BASE_DIR = "/sdcard/PROJETO_TIRINHAS/personagens/sofia_sheslocker"
BOCAS_DIR = os.path.join(BASE_DIR, "bocas")
DB_PATH = os.path.join(BASE_DIR, "banco_sheslocker.db")

CENTRO_X_ALVO = 720
CENTRO_Y_ALVO_BOCA = 820  # centro dos lábios, conforme a grade mestre do projeto

# 🔧 AJUSTE ISSO VISUALMENTE após o primeiro teste — não é um valor travado
ALTURA_ALVO_BOCA = 90

LIMIAR_ALPHA = 10


# ============================================================
# BANCO DE DADOS
# ============================================================

def preparar_tabela(conexao: sqlite3.Connection) -> None:
    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS calibracao_bocas (
            arquivo TEXT PRIMARY KEY,
            escala REAL NOT NULL,
            offset_x INTEGER NOT NULL,
            offset_y INTEGER NOT NULL,
            bbox_original TEXT
        )
        """
    )
    conexao.commit()


def salvar_calibracao(
    conexao: sqlite3.Connection,
    arquivo: str,
    escala: float,
    offset_x: int,
    offset_y: int,
    bbox_original: tuple,
) -> None:
    conexao.execute(
        """
        INSERT INTO calibracao_bocas (arquivo, escala, offset_x, offset_y, bbox_original)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(arquivo) DO UPDATE SET
            escala = excluded.escala,
            offset_x = excluded.offset_x,
            offset_y = excluded.offset_y,
            bbox_original = excluded.bbox_original
        """,
        (arquivo, escala, offset_x, offset_y, str(bbox_original)),
    )


# ============================================================
# MEDIÇÃO
# ============================================================

def obter_bbox_conteudo(imagem: Image.Image) -> tuple:
    canal_alpha = imagem.split()[3]
    mascara = canal_alpha.point(lambda a: 255 if a > LIMIAR_ALPHA else 0)
    return mascara.getbbox()


def calcular_calibracao_boca(bbox: tuple) -> Tuple[float, int, int]:
    """
    Alinha pelo CENTRO do conteúdo (não pela base) — a boca deve
    ficar centralizada em (720, 820), não encostada como o queixo.
    """
    esquerda, topo, direita, base = bbox
    altura_conteudo = base - topo

    escala = ALTURA_ALVO_BOCA / altura_conteudo

    centro_x_escalado = ((esquerda + direita) / 2) * escala
    centro_y_escalado = ((topo + base) / 2) * escala

    offset_x = round(CENTRO_X_ALVO - centro_x_escalado)
    offset_y = round(CENTRO_Y_ALVO_BOCA - centro_y_escalado)

    return escala, offset_x, offset_y


# ============================================================
# PIPELINE
# ============================================================

def executar() -> None:
    if not os.path.exists(BOCAS_DIR):
        print(f"❌ Pasta de bocas não encontrada: {BOCAS_DIR}")
        return

    conexao = sqlite3.connect(DB_PATH)
    preparar_tabela(conexao)

    arquivos = sorted(f for f in os.listdir(BOCAS_DIR) if f.endswith(".png"))
    if not arquivos:
        print("Nenhum arquivo .png encontrado na pasta de bocas.")
        return

    print("=" * 60)
    print(f"👄 MEDINDO {len(arquivos)} BOCA(S)  (altura-alvo atual: {ALTURA_ALVO_BOCA}px)")
    print("=" * 60)

    for arq in arquivos:
        caminho = os.path.join(BOCAS_DIR, arq)
        imagem = Image.open(caminho).convert("RGBA")

        bbox = obter_bbox_conteudo(imagem)
        if bbox is None:
            print(f"⚠️  {arq:<28} | vazio/transparente — pulando")
            continue

        escala, offset_x, offset_y = calcular_calibracao_boca(bbox)
        salvar_calibracao(conexao, arq, escala, offset_x, offset_y, bbox)

        print(
            f"   {arq:<28} | escala={escala:.3f}  offset=({offset_x}, {offset_y})  bbox_original={bbox}"
        )

    conexao.commit()
    conexao.close()
    print("\n✅ Calibração salva em 'calibracao_bocas'.")
    print("   Gere UM painel de teste e ajuste ALTURA_ALVO_BOCA se a boca ficar grande/pequena demais.")


if __name__ == "__main__":
    executar()
