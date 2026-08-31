# Sofia Sheslocker - Engine Modular de Tirinhas 2D

Pipeline automatizado para geração modular de tirinhas e painéis usando Python, SQLite e Pillow. Projetado para rodar 100% em ambiente mobile (Acode + Termux + Android).

## 📐 Contrato da Grade Mestre
O sistema obedece rigorosamente às coordenadas fixas do Canvas Mestre (1440 × 3200 px):
- **Eixo Central (X):** 720
- **Linha dos Olhos (Y):** 640
- **Centro da Boca (Y):** 820
- **Início do Pescoço (Y):** 1040
- **Região do Corpo (Y):** 1056 até 3200

## 📁 Estrutura de Pastas
- `/bocas`: Assets individuais de sincronização e fonemas.
- `/expressoes`: Rostos contendo as expressões faciais isoladas.
- `/poses`: Vetores ou silhuetas transparentes do corpo.
- `/*.py`: Scripts de calibração, medição geométrica e composição de camadas.
