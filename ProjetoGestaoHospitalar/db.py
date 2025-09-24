import sqlite3
import hashlib

DB_NAME = "hospital.db"

def criar_tabelas():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabela de utilizadores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilizadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            perfil TEXT CHECK(perfil IN ('admin', 'funcionario')) NOT NULL
        )
    """)

    # Tabela de pacientes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            data_nascimento TEXT NOT NULL,
            contacto TEXT,
            email TEXT
        )
    """)

    # Tabela de médicos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            especialidade TEXT NOT NULL,
            horario TEXT
        )
    """)

    # Tabela de consultas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consultas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            medico_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL,
            custo REAL NOT NULL,
            FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
            FOREIGN KEY (medico_id) REFERENCES medicos(id)
        )
    """)

    # Tabela de pagamentos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            consulta_id INTEGER NOT NULL,
            valor REAL NOT NULL,
            data_pagamento TEXT,
            metodo TEXT NOT NULL,
            status TEXT DEFAULT 'pendente',
            FOREIGN KEY (consulta_id) REFERENCES consultas(id)
        )
    """)

    conn.commit()
    conn.close()


def adicionar_admin_default():
    """Cria utilizador admin se ainda não existir"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # password "1234" encriptada em SHA256
    password_hash = hashlib.sha256("1234".encode()).hexdigest()

    cursor.execute("""
        INSERT OR IGNORE INTO utilizadores (nome, email, password, perfil)
        VALUES (?, ?, ?, ?)
    """, ("Administrador", "admin@hospital.com", password_hash, "admin"))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    criar_tabelas()
    adicionar_admin_default()
    print("✅ Base de dados e tabelas criadas com sucesso!")
    print("🔑 Utilizador admin -> email: admin@hospital.com | password: 1234")
