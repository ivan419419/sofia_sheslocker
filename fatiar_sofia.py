#!/usr/bin/env python3

from PIL import Image
from pathlib import Path

# ============================================================
# CONFIGURAÇÃO DA SOFIA
# ============================================================

ARQUIVO = Path("personagem_base.png")

# Resolução oficial do banco
LARGURA_FINAL = 1440
ALTURA_FINAL = 3200

# Coordenadas determinadas visualmente
Y_CORTE_PESCOCO = 430
Y_INICIO_CORPO = 415

# Margem superior da cabeça
MARGEM_CABECA = 10

# ============================================================
# DIRETÓRIOS DE SAÍDA
# ============================================================

DIR_EXPRESSOES = Path("expressoes")
DIR_POSES = Path("poses")

DIR_EXPRESSOES.mkdir(parents=True, exist_ok=True)
DIR_POSES.mkdir(parents=True, exist_ok=True)

# ============================================================
# ABRIR IMAGEM
# ============================================================

if not ARQUIVO.exists():
    raise FileNotFoundError(
        f"Arquivo não encontrado: {ARQUIVO.resolve()}"
    )

img = Image.open(ARQUIVO).convert("RGBA")

largura, altura = img.size

print("=" * 60)
print("FATIAMENTO DA SOFIA")
print("=" * 60)
print(f"Imagem original : {largura} x {altura}")
print(f"Y início corpo  : {Y_INICIO_CORPO}")
print(f"Y referência    : {Y_CORTE_PESCOCO}")
print(f"Canvas final    : {LARGURA_FINAL} x {ALTURA_FINAL}")
print("=" * 60)

# ============================================================
# 1. CABEÇA ORIGINAL
# ============================================================

# Mantemos uma pequena margem para garantir que nenhum detalhe
# do cabelo/rosto seja cortado.

y_cabeca_final = min(
    Y_CORTE_PESCOCO + MARGEM_CABECA,
    altura
)

cabeca = img.crop(
    (0, 0, largura, y_cabeca_final)
)

# ============================================================
# 2. CORPO
# ============================================================

# Começamos em 415 para manter uma pequena sobreposição
# com a região do pescoço.

corpo = img.crop(
    (0, Y_INICIO_CORPO, largura, altura)
)

# ============================================================
# 3. CRIAR CANVAS OFICIAL DA CABEÇA
# ============================================================

canvas_cabeca = Image.new(
    "RGBA",
    (LARGURA_FINAL, ALTURA_FINAL),
    (255, 255, 255, 0)
)

# Escala proporcional da imagem original
escala_x = LARGURA_FINAL / largura
escala_y = ALTURA_FINAL / altura

# Como a proporção é praticamente idêntica,
# usamos uma escala única.

escala = min(escala_x, escala_y)

nova_largura = round(largura * escala)
nova_altura = round(y_cabeca_final * escala)

cabeca_redim = cabeca.resize(
    (nova_largura, nova_altura),
    Image.Resampling.LANCZOS
)

# Centralizar horizontalmente
x = (LARGURA_FINAL - nova_largura) // 2

canvas_cabeca.alpha_composite(
    cabeca_redim,
    (x, 0)
)

# ============================================================
# 4. CRIAR CANVAS OFICIAL DO CORPO
# ============================================================

canvas_corpo = Image.new(
    "RGBA",
    (LARGURA_FINAL, ALTURA_FINAL),
    (255, 255, 255, 0)
)

nova_largura_corpo = round(largura * escala)
nova_altura_corpo = round((altura - Y_INICIO_CORPO) * escala)

corpo_redim = corpo.resize(
    (nova_largura_corpo, nova_altura_corpo),
    Image.Resampling.LANCZOS
)

x_corpo = (LARGURA_FINAL - nova_largura_corpo) // 2

# A posição vertical do corpo no canvas final
y_corpo = round(Y_INICIO_CORPO * escala)

canvas_corpo.alpha_composite(
    corpo_redim,
    (x_corpo, y_corpo)
)

# ============================================================
# 5. FUNDO BRANCO PARA VERSÕES DE COLORIR
# ============================================================

def colocar_fundo_branco(imagem):
    fundo = Image.new(
        "RGBA",
        imagem.size,
        (255, 255, 255, 255)
    )

    fundo.alpha_composite(imagem)

    return fundo.convert("RGB")


cabeca_branca = colocar_fundo_branco(canvas_cabeca)
corpo_branco = colocar_fundo_branco(canvas_corpo)

# ============================================================
# 6. SALVAR
# ============================================================

arquivo_cabeca = DIR_EXPRESSOES / "neutra_base.png"
arquivo_corpo = DIR_POSES / "pose_base_frente.png"

cabeca_branca.save(
    arquivo_cabeca,
    "PNG"
)

corpo_branco.save(
    arquivo_corpo,
    "PNG"
)

# ============================================================
# 7. INFORMAÇÕES FINAIS
# ============================================================

print()
print("PROCESSAMENTO CONCLUÍDO!")
print()
print(f"✓ Cabeça : {arquivo_cabeca}")
print(f"✓ Corpo  : {arquivo_corpo}")
print()
print("Dimensões dos arquivos:")
print(f"✓ {arquivo_cabeca}: {cabeca_branca.size}")
print(f"✓ {arquivo_corpo}: {corpo_branco.size}")
print()
print("ÂNCORA:")
print(f"✓ Centro X = {LARGURA_FINAL // 2}")
print(f"✓ Y referência ≈ {round(Y_CORTE_PESCOCO * escala)} px")
print(f"✓ Y corpo ≈ {round(Y_INICIO_CORPO * escala)} px")
print()
print("=" * 60)
