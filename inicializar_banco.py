import sqlite3

def criar_tabelas():
    conn = sqlite3.connect("banco_sheslocker.db")
    cursor = conn.cursor()

    # 1. Tabela de Poses (Corpos)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS poses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arquivo TEXT UNIQUE,
        nome TEXT,
        categoria TEXT,
        centro_x INTEGER DEFAULT 720,
        ancora_pescoco_y INTEGER DEFAULT 1040
    );
    """)

    # 2. Tabela de Expressões (Rostos)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expressoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arquivo TEXT UNIQUE,
        nome TEXT
    );
    """)

    # 3. Tabela de Bocas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bocas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arquivo TEXT UNIQUE,
        fonema TEXT
    );
    """)

    # 4. Calibração de Expressões (Corrige o problema do rosto gigante)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calibracao_expressoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arquivo TEXT UNIQUE,
        escala REAL DEFAULT 1.0,
        offset_x INTEGER DEFAULT 0,
        offset_y INTEGER DEFAULT 0
    );
    """)

    # 5. Calibração de Bocas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calibracao_bocas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arquivo TEXT UNIQUE,
        escala REAL DEFAULT 1.0,
        offset_x INTEGER DEFAULT 0,
        offset_y INTEGER DEFAULT 0
    );
    """)

    # 6. Registro de Combinações Geradas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS combinacoes_geradas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pose_id INTEGER,
        expressao_id INTEGER,
        boca_id INTEGER,
        arquivo_resultado TEXT,
        data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()
    conn.close()
    print("✨ Banco de dados 'banco_sheslocker.db' inicializado com todas as tabelas corrigidas!")

if __name__ == "__main__":
    criar_tabelas()
