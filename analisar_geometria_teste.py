"""
ANALISADOR GEOMÉTRICO PROFISSIONAL - SOFIA SHESLOCKER v1.0
Mapeia a anatomia real da personagem para definir âncoras de encaixe modulares.
"""

import os
from PIL import Image

# Caminho da sua personagem matriz (841x1870)
IMAGEM_MATRIZ = "personagem_base.png"

def analisar_geometria_sofia():
    if not os.path.exists(IMAGEM_MATRIZ):
        print(f"❌ Erro: O arquivo {IMAGEM_MATRIZ} não foi encontrado.")
        return

    # 1. Carregar e converter para RGBA para garantir leitura de transparência
    img = Image.open(IMAGEM_MATRIZ).convert("RGBA")
    w, h = img.size
    pix = img.load()

    print("=" * 60)
    print("🔍 INICIANDO MAPEAMENTO ANATÔMICO DA MATRIZ")
    print("=" * 60)

    # 2. Localizar a Bounding Box Real (onde há tinta, ignorando o fundo)
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            # Considera pixel de desenho se o Alpha for > 15 e não for branco puro
            r, g, b, a = pix[x, y]
            if a > 15 and not (r > 250 and g > 250 and b > 250):
                xs.append(x)
                ys.append(y)

    if not xs:
        print("❌ Falha crítica: Nenhuma silhueta detectada. Verifique o fundo da imagem.")
        return

    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    centro_x_real = (x_min + x_max) // 2

    # 3. Identificar a Região do Pescoço (A Menor Largura na parte superior)
    # Procuramos o pescoço entre 35% e 50% da altura da silhueta
    zona_pescoco_inicio = y_min + int((y_max - y_min) * 0.35)
    zona_pescoco_fim = y_min + int((y_max - y_min) * 0.50)
    
    larguras = []
    for y in range(zona_pescoco_inicio, zona_pescoco_fim):
        linha_x = [x for x in range(x_min, x_max) if pix[x, y][3] > 50]
        if linha_x:
            larguras.append((y, max(linha_x) - min(linha_x)))

    # A linha com a menor largura na zona de busca é o nosso ponto de encaixe (Âncora)
    ancora_y = sorted(larguras, key=lambda item: item[1])[0][0]

    print(f"📏 Resolução Original: {w}x{h} px")
    print(f"👤 Silhueta Sofia: X({x_min}-{x_max}) | Y({y_min}-{y_max})")
    print(f"🎯 Âncora de Encaixe (Pescoço): Y = {ancora_y} px")
    print(f"📍 Centro Horizontal: X = {centro_x_real} px")
    print("-" * 60)

    # 4. Sugestão de Metadados para o Canvas Oficial (1440x3200)
    escala = 3200 / (y_max - y_min) # Fator de escala para ocupar a altura máxima
    print("🚀 DADOS PARA O CANVAS MODULAR (1440x3200):")
    print(f"   - Fator de Escala Sugerido: {escala:.2f}")
    print(f"   - Nova Âncora Y (Normalizada): {int((ancora_y - y_min) * escala)} px")
    print("=" * 60)
    
    print("\n✅ Geometria mapeada. Pronto para o script de fatiamento modular.")

if __name__ == "__main__":
    analisar_geometria_sofia()