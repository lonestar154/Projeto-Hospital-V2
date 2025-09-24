import sqlite3
from db import criar_tabelas
from db import init_db, add_default_users

init_db()
add_default_users()

DB_NAME = "hospital.db"

# Funções Genéricas
def executar_query(query, params=(), fetch=False):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, params)
    resultado = cursor.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return resultado

# Gestão de Pacientes
def menu_pacientes():
    while True:
        print("\n=== Gestão de Pacientes ===")
        print("1 - Registar Paciente")
        print("2 - Listar Pacientes")
        print("3 - Editar Paciente")
        print("4 - Remover Paciente")
        print("0 - Voltar")

        opcao = input("Escolha: ")
        if opcao == "1":
            nome = input("Nome: ")
            data_nasc = input("Data de nascimento (DD/MM/AAAA): ")
            contacto = input("Contacto: ")
            email = input("Email: ")
            executar_query(
                "INSERT INTO pacientes (nome, data_nascimento, contacto, email) VALUES (?, ?, ?, ?)",
                (nome, data_nasc, contacto, email)
            )
            print("✅ Paciente registado com sucesso!")
        elif opcao == "2":
            pacientes = executar_query("SELECT * FROM pacientes", fetch=True)
            print("\n--- Lista de Pacientes ---")
            for p in pacientes:
                print(f"ID: {p[0]}, Nome: {p[1]}, Nascimento: {p[2]}, Contacto: {p[3]}, Email: {p[4]}")
        elif opcao == "3":
            id_paciente = input("ID do paciente a editar: ")
            nome = input("Novo nome: ")
            contacto = input("Novo contacto: ")
            executar_query(
                "UPDATE pacientes SET nome=?, contacto=? WHERE id=?",
                (nome, contacto, id_paciente)
            )
            print("✏️ Paciente atualizado.")
        elif opcao == "4":
            id_paciente = input("ID do paciente a remover: ")
            executar_query("DELETE FROM pacientes WHERE id=?", (id_paciente,))
            print("🗑️ Paciente removido.")
        elif opcao == "0":
            break
        else:
            print("❌ Opção inválida!")

# Gestão de Médicos
def menu_medicos():
    while True:
        print("\n=== Gestão de Médicos ===")
        print("1 - Registar Médico")
        print("2 - Listar Médicos")
        print("3 - Editar Médico")
        print("4 - Remover Médico")
        print("0 - Voltar")

        opcao = input("Escolha: ")
        if opcao == "1":
            nome = input("Nome: ")
            especialidade = input("Especialidade: ")
            horario = input("Horário: ")
            executar_query(
                "INSERT INTO medicos (nome, especialidade, horario) VALUES (?, ?, ?)",
                (nome, especialidade, horario)
            )
            print("✅ Médico registado!")
        elif opcao == "2":
            medicos = executar_query("SELECT * FROM medicos", fetch=True)
            print("\n--- Lista de Médicos ---")
            for m in medicos:
                print(f"ID: {m[0]}, Nome: {m[1]}, Especialidade: {m[2]}, Horário: {m[3]}")
        elif opcao == "3":
            id_medico = input("ID do médico a editar: ")
            nome = input("Novo nome: ")
            especialidade = input("Nova especialidade: ")
            executar_query(
                "UPDATE medicos SET nome=?, especialidade=? WHERE id=?",
                (nome, especialidade, id_medico)
            )
            print("✏️ Médico atualizado.")
        elif opcao == "4":
            id_medico = input("ID do médico a remover: ")
            executar_query("DELETE FROM medicos WHERE id=?", (id_medico,))
            print("🗑️ Médico removido.")
        elif opcao == "0":
            break
        else:
            print("❌ Opção inválida!")

# Gestão de Consultas
def menu_consultas():
    while True:
        print("\n=== Gestão de Consultas ===")
        print("1 - Agendar Consulta")
        print("2 - Listar Consultas")
        print("3 - Cancelar Consulta")
        print("0 - Voltar")

        opcao = input("Escolha: ")
        if opcao == "1":
            paciente_id = input("ID do paciente: ")
            medico_id = input("ID do médico: ")
            data = input("Data (DD/MM/AAAA): ")
            hora = input("Hora (HH:MM): ")
            custo = input("Custo: ")
            executar_query(
                "INSERT INTO consultas (paciente_id, medico_id, data, hora, custo) VALUES (?, ?, ?, ?, ?)",
                (paciente_id, medico_id, data, hora, custo)
            )
            print("✅ Consulta agendada!")
        elif opcao == "2":
            consultas = executar_query("""
                SELECT c.id, p.nome, m.nome, c.data, c.hora, c.custo
                FROM consultas c
                JOIN pacientes p ON c.paciente_id = p.id
                JOIN medicos m ON c.medico_id = m.id
            """, fetch=True)
            print("\n--- Consultas ---")
            for c in consultas:
                print(f"ID: {c[0]}, Paciente: {c[1]}, Médico: {c[2]}, Data: {c[3]}, Hora: {c[4]}, Custo: {c[5]}€")
        elif opcao == "3":
            id_consulta = input("ID da consulta a cancelar: ")
            executar_query("DELETE FROM consultas WHERE id=?", (id_consulta,))
            print("🗑️ Consulta cancelada.")
        elif opcao == "0":
            break
        else:
            print("❌ Opção inválida!")

# Gestão de Pagamentos 
def menu_pagamentos():
    while True:
        print("\n=== Gestão de Pagamentos ===")
        print("1 - Registar Pagamento")
        print("2 - Listar Pagamentos")
        print("0 - Voltar")

        opcao = input("Escolha: ")
        if opcao == "1":
            consulta_id = input("ID da consulta: ")
            valor = input("Valor pago: ")
            data = input("Data de pagamento (DD/MM/AAAA): ")
            metodo = input("Método de pagamento (dinheiro/cartão): ")
            executar_query(
                "INSERT INTO pagamentos (consulta_id, valor, data_pagamento, metodo) VALUES (?, ?, ?, ?)",
                (consulta_id, valor, data, metodo)
            )
            print("✅ Pagamento registado!")
        elif opcao == "2":
            pagamentos = executar_query("""
                SELECT p.id, c.id, p.valor, p.data_pagamento, p.metodo
                FROM pagamentos p
                JOIN consultas c ON p.consulta_id = c.id
            """, fetch=True)
            print("\n--- Pagamentos ---")
            for pg in pagamentos:
                print(f"ID: {pg[0]}, Consulta: {pg[1]}, Valor: {pg[2]}€, Data: {pg[3]}, Método: {pg[4]}")
        elif opcao == "0":
            break
        else:
            print("❌ Opção inválida!")

# Gestão de Utilizadores
def menu_utilizadores():
    while True:
        print("\n=== Gestão de Utilizadores ===")
        print("1 - Registar Utilizador")
        print("2 - Listar Utilizadores")
        print("0 - Voltar")

        opcao = input("Escolha: ")
        if opcao == "1":
            nome = input("Nome: ")
            email = input("Email: ")
            password = input("Password: ")
            perfil = input("Perfil (admin/funcionario): ")
            executar_query(
                "INSERT INTO utilizadores (nome, email, password, perfil) VALUES (?, ?, ?, ?)",
                (nome, email, password, perfil)
            )
            print("✅ Utilizador registado!")
        elif opcao == "2":
            utilizadores = executar_query("SELECT id, nome, email, perfil FROM utilizadores", fetch=True)
            print("\n--- Utilizadores ---")
            for u in utilizadores:
                print(f"ID: {u[0]}, Nome: {u[1]}, Email: {u[2]}, Perfil: {u[3]}")
        elif opcao == "0":
            break
        else:
            print("❌ Opção inválida!")

# Menu Principal
def menu_principal():
    while True:
        print("\n=== Sistema de Gestão Hospitalar ===")
        print("1 - Gestão de Pacientes")
        print("2 - Gestão de Médicos")
        print("3 - Gestão de Consultas")
        print("4 - Gestão de Pagamentos")
        print("5 - Gestão de Utilizadores")
        print("0 - Sair")

        opcao = input("Escolha: ")
        if opcao == "1":
            menu_pacientes()
        elif opcao == "2":
            menu_medicos()
        elif opcao == "3":
            menu_consultas()
        elif opcao == "4":
            menu_pagamentos()
        elif opcao == "5":
            menu_utilizadores()
        elif opcao == "0":
            print("👋 A sair...")
            break
        else:
            print("❌ Opção inválida!")

if __name__ == "__main__":
    criar_tabelas()
    menu_principal()
