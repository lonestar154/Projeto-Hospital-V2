# seed_admin.py
import sqlite3
import hashlib

DB_NAME = "hospital.db"

def criar_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # criar admin com password em hash SHA256
    nome = "admin"
    email = "admin@hospital.com"
    password = "1234"
    perfil = "admin"
    password_hash = hashlib.sha256(password.encode()).hexdigest()


    cur.execute("SELECT * FROM utilizadores WHERE email=?", (email,))
    if cur.fetchone():
        print("⚠️ Admin já existe.")
    else:
        cur.execute(
            "INSERT INTO utilizadores (nome, email, password, perfil) VALUES (?,?,?,?)",
            (nome, email, password_hash, perfil),
        )
        conn.commit()
        print("✅ Admin criado com sucesso!")
        print(f"Login com -> email: {email} | password: {password}")

    conn.close()


if __name__ == "__main__":
    criar_admin()