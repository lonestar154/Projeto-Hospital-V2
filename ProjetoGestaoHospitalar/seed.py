# seed.py
import sqlite3
from datetime import datetime, timedelta
import hashlib

DB_PATH = "hospital.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def seed():
    with get_conn() as conn:
        cur = conn.cursor()

        # Utilizadores 
        cur.execute("DELETE FROM utilizadores")
        utilizadores = [
            ("admin", "admin@hospital.pt", hash_password("admin123"), "admin"),
            ("joana", "joana@hospital.pt", hash_password("func123"), "funcionario"),
        ]
        cur.executemany(
            "INSERT INTO utilizadores (nome, email, password, perfil) VALUES (?,?,?,?)",
            utilizadores
        )

        # ---------- Pacientes ----------
        cur.execute("DELETE FROM pacientes")
        pacientes = [
            ("Carlos Silva", "1985-04-12", "912345678", "carlos@mail.pt"),
            ("Maria Fernandes", "1990-07-22", "934567890", "maria@mail.pt"),
            ("João Costa", "1978-11-05", "965432198", "joao@mail.pt"),
        ]
        cur.executemany(
            "INSERT INTO pacientes (nome, data_nascimento, contacto, email) VALUES (?,?,?,?)",
            pacientes
        )

        # ---------- Médicos ----------
        cur.execute("DELETE FROM medicos")
        medicos = [
            ("Dr. António Rocha", "Cardiologia", "09:00-17:00"),
            ("Dra. Beatriz Gomes", "Dermatologia", "10:00-18:00"),
            ("Dr. Luís Matos", "Pediatria", "08:00-16:00"),
        ]
        cur.executemany(
            "INSERT INTO medicos (nome, especialidade, horario) VALUES (?,?,?)",
            medicos
        )

        # ---------- Consultas ----------
        cur.execute("DELETE FROM consultas")
        consultas = []
        hoje = datetime.now().date()
        for i in range(3):
            data = (hoje + timedelta(days=i)).strftime("%Y-%m-%d")
            consultas.append((1, 1, data, "10:00", 50.0 + i * 10))
            consultas.append((2, 2, data, "14:00", 60.0 + i * 10))
            consultas.append((3, 3, data, "09:30", 70.0 + i * 10))
        cur.executemany(
            "INSERT INTO consultas (paciente_id, medico_id, data, hora, custo) VALUES (?,?,?,?,?)",
            consultas
        )

        # ---------- Pagamentos ----------
        cur.execute("DELETE FROM pagamentos")
        pagamentos = [
            (1, 50.0, datetime.now().strftime("%Y-%m-%d %H:%M"), "MBWAY", "pago"),
            (2, 60.0, None, "cartão", "pendente"),
        ]
        cur.executemany(
            "INSERT INTO pagamentos (consulta_id, valor, data_pagamento, metodo, status) VALUES (?,?,?,?,?)",
            pagamentos
        )

        conn.commit()
        print("🌱 Base de dados preenchida com dados de exemplo!")

if __name__ == "__main__":
    seed()
