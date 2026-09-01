# 🎭 Sofia Sheslocker - Engine Modular de Tirinhas 2D

Este repositório contém o motor modular automatizado para geração, triagem e composição de histórias em quadrinhos da personagem protagonista Sofia. O sistema funciona 100% em ambiente móvel (Android via Termux e Acode) integrado com processamento de IA em nuvem (Kaggle/ComfyUI).

---

## 📐 1. Contrato Geométrico da Grade Mestre

Para garantir o alinhamento anatômico perfeito e evitar falhas de escala (como o efeito de "cabeça flutuante" ou desproporcional), todas as imagens geradas devem seguir rigorosamente as coordenadas de ancoragem baseadas no arquivo mestre de **1440 × 3200 px**:

| Âncora Anatômica | Posição no Eixo Y (Pixels) |
| :--- | :--- |
| **Top da Cabeça** | Y = 79 |
| **Linha dos Olhos** | Y = 303 |
| **Nariz** | Y = 355 |
| **Boca (Eixo de Rotação)** | Y = 405 |
| **Queixo** | Y = 430 |
| **Base do Pescoço (Encaixe)** | Y = 480 |
| **Linha da Cintura** | Y = 860 |
| **Barra do Vestido (Curto/Longo)**| Y = 1065 / Y = 1325 |
| **Pé (Linha de Chão / Base)** | Y = 1496 |

*O eixo X padrão para centralização do corpo e do rosto é fixado rigidamente em **X = 720**.*

---

## 🤖 2. Pipeline de Triagem Automática (Bot do Telegram)

O arquivo `bot_alimentador.py` gerencia o recebimento de assets brutos diretamente pelo Telegram, tratando o arquivo em lote através da biblioteca **Pillow (PIL)**:
1. **Injeção de Canal Alfa:** Força imagens `.jpg` ou `.png` opacas a adotarem o formato `RGBA`.
2. **Croma Limpo:** Varre e elimina pixels de fundo branco/cinza claro, tornando a transparência nativa.
3. **Classificação Anatômica:** Calcula a proporção (`Altura / Largura`). Se for maior que `1.5`, classifica automaticamente como **Pose/Corpo** e move para `./poses/`. Caso contrário, classifica como **Expressão/Rosto** e envia para `./expressoes/`.
4. **Indexação:** Salva os registros e caminhos no banco de dados relacional local `banco_sheslocker.db` (SQLite3).

---

## ☁️ 3. Integração com GPU Externa (Kaggle & ComfyUI)

Para geração de novos frames mantendo a consistência do traço sem sobrecarregar o hardware do celular, o script `enviar_para_kaggle.py` conecta-se à API do Kaggle via Token de Acesso Privado:
* **Entrada Aceita:** Imagens técnicas de alto contraste (linhas brancas em fundo preto puro, recomendável `691 × 1536 px`).
* **Destino:** `ivan419419/sofia-sheslocker-dataset`.
* **Aplicação:** Carregamento instantâneo via nós de leitura de Dataset no **ComfyUI** alimentando as redes de controle de traço geométrico (**ControlNet Scribble/Lineart**).

---

## 🛠️ 4. Como Executar o Ecossistema no Termux

### Inicializar as Tabelas do Banco de Dados:
```bash
python inicializar_banco.py
```

### Ativar o Servidor de Triagem do Telegram:
```bash
python bot_alimentador.py
```

### Sincronizar Assets Mestres com o Kaggle:
```bash
python enviar_para_kaggle.py
```
