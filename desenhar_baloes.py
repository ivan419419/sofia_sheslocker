#!/usr/bin/env python3
"""
SISTEMA SOFIA MODULAR v4.0 – RENDERIZADOR DE BALÕES DE DIÁLOGO
Calcula o tamanho do texto, quebra linhas automaticamente, desenha
o balão com cantos arredondados e o rabicho apontando para a personagem.
"""
import os
from PIL import Image, ImageDraw, ImageFont

# Caminho da fonte padrão nativa do Android no ambiente do Termux
CAMINHO_FONTE = "/system/fonts/Roboto-Regular.ttf"
DIR_TIRAS = "tiras"
SAIDA_FINAL = "tiras_com_texto"

os.makedirs(SAIDA_FINAL, exist_ok=True)

def quebrar_texto(texto, font, largura_maxima):
    """Quebra o texto em várias linhas para garantir que caiba no balão."""
    palavras = texto.split()
    linhas = []
    linha_atual = []

    for palavra in palavras:
        test_linha = ' '.join(linha_atual + [palavra])
        # Pega a largura da linha de teste usando o método moderno do Pillow
        bbox = font.getbbox(test_linha)
        largura_linha = bbox[2] - bbox[0]
        
        if largura_linha <= largura_maxima:
            linha_atual.append(palavra)
        else:
            if linha_atual:
                linhas.append(' '.join(linha_atual))
            linha_atual = [palavra]
            
    if linha_atual:
        linhas.append(' '.join(linha_atual))
    return linhas

def injetar_balao_texto(caminho_imagem, texto_diálogo):
    """Desenha o balão de fala perfeitamente centralizado no topo da imagem."""
    if not os.path.exists(caminho_imagem):
        return None

    img = Image.open(caminho_imagem).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # 1. Configuração da Fonte (Tamanho 42px para alta resolução 1440x3200)
    tamanho_fonte = 42
    try:
        font = ImageFont.truetype(CAMINHO_FONTE, tamanho_fonte)
    except IOError:
        # Fallback de segurança caso o Android use outro padrão
        font = ImageFont.load_default()
        print("⚠️  Aviso: Fonte Roboto nao encontrada, usando fonte padrao do Pillow.")

    # 2. Processamento do Texto e Quebra de Linhas
    largura_maxima_texto = 800  # O balão não passará dessa largura
    linhas = quebrar_texto(texto_diálogo, font, largura_maxima_texto)

    # Calcula as dimensões que o texto ocupará de verdade
    altura_linha = font.getbbox("Tg")[3] - font.getbbox("Tg")[1] + 10
    largura_real_balao = 0
    
    for linha in linhas:
        w_linha = font.getbbox(linha)[2] - font.getbbox(linha)[0]
        if w_linha > largura_real_balao:
            largura_real_balao = w_linha

    altura_real_balao = altura_linha * len(linhas)

    # Margens internas (padding) para o texto respirar dentro do balão
    margem = 40
    box_w = largura_real_balao + (margem * 2)
    box_h = altura_real_balao + (margem * 2)

    # 3. Coordenadas de Posicionamento (Centralizado no eixo X=720 do Canvas Master)
    centro_x = 720
    # Região do topo reservada para o texto (Y=250)
    centro_y = 250 

    x0 = centro_x - (box_w // 2)
    y0 = centro_y - (box_h // 2)
    x1 = centro_x + (box_w // 2)
    y1 = centro_y + (box_h // 2)

    # 4. DESENHO DO BALÃO DE QUADRINHO (Fundo branco com contorno preto grosso)
    # Desenha o retângulo de cantos arredondados (raio de 30px)
    draw.rounded_rectangle(
        [x0, y0, x1, y1], 
        radius=30, 
        fill=(255, 255, 255, 255), 
        outline=(0, 0, 0, 255), 
        width=6
    )

    # Desenha o Rabicho (A pontinha do balão apontando para a cabeça da Sofia)
    # Coordenadas do triângulo ligando a base do balão ao topo da cabeça
    pontos_rabicho = [
        (centro_x - 25, y1 - 4),  # Base esquerda
        (centro_x + 25, y1 - 4),  # Base direita
        (centro_x, y1 + 50)       # Ponta mirando na cabeça
    ]
    draw.polygon(pontos_rabicho, fill=(255, 255, 255, 255), outline=None)
    # Desenha as linhas pretas laterais do rabicho para fundir com o contorno
    draw.line([pontos_rabicho[0], pontos_rabicho[2]], fill=(0, 0, 0, 255), width=6)
    draw.line([pontos_rabicho[1], pontos_rabicho[2]], fill=(0, 0, 0, 255), width=6)

    # 5. ESCREVER O TEXTO DENTRO DO BALÃO
    y_atual = y0 + margem
    for linha in linhas:
        w_l = font.getbbox(linha)[2] - font.getbbox(linha)[0]
        # Centraliza o texto linha por linha dentro do próprio balão
        x_atual = x0 + (box_w - w_l) // 2
        draw.text((x_atual, y_atual), linha, fill=(0, 0, 0, 255), font=font)
        y_atual += altura_linha

    return img.convert("RGB")

def processar_saga_completa():
    print("=" * 65)
    # Roteiro Filosófico e Crítico da Saga 1 (Estilo Mafalda/Calvin)
    DIALÓGOS_SAGA = {
        "01_painel_sofia.png": "Dizem que o novo smartphone mudará a minha vida... Mas ela continua exatamente igual, só que agora com mais notificações.",
        "02_painel_sofia.png": "Por que gastamos tanto tempo olhando para telas brilhantes tentando escapar da nossa própria realidade offline?",
        "03_painel_sofia.png": "A inteligência artificial automatizou as respostas rápidas... Pena que os humanos desaprenderam as perguntas profundas.",
        "04_painel_sofia.png": "O progresso digital é fascinante! Conseguimos nos conectar com o mundo inteiro, menos com quem está sentado do nosso lado.",
        "05_painel_sofia.png": "Comprei a ilusão do consumismo tecnológico na vitrine. No fim das contas, quem foi comprado fui eu.",
        "06_painel_sofia.png": "A verdadeira evolução não está no próximo processador mais rápido, mas na nossa capacidade de parar e apenas pensar."
    }

    print("✍️  INICIANDO IMPRESSÃO DE BALÕES DE DIÁLOGO NAS TIRAS")
    print("=" * 65)

    sucessos = 0
    for nome_arquivo, texto in DIALÓGOS_SAGA.items():
        caminho_entrada = os.path.join(DIR_TIRAS, nome_arquivo)
        
        if os.path.exists(caminho_entrada):
            img_final = injetar_balao_texto(caminho_entrada, texto)
            if img_final:
                caminho_saida = os.path.join(SAIDA_FINAL, nome_arquivo)
                img_final.save(caminho_saida, "PNG", quality=98)
                print(f"   [TEXTO OK] -> {nome_arquivo} gravado em /{SAIDA_FINAL}/")
                sucessos += 1
        else:
            print(f"   [PULADO]   -> {nome_arquivo} nao encontrado em /{DIR_TIRAS}/")

    print("-" * 65)
    if sucessos > 0:
        print(f"🏆 CONCLUÍDO! {sucessos} tirinhas finais com texto e balões geradas!")
        print(f"📂 Verifique os resultados na pasta: {SAIDA_FINAL}/")
    else:
        print("⚠️  Aviso: Nenhuma tira da pasta /tiras/ foi processada. Certifique-se de que a Saga foi gerada no passo anterior.")
    print("=" * 65)

if __name__ == "__main__":
    processar_saga_completa()
