# gui.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import sqlite3
import hashlib
from datetime import datetime
from tkcalendar import Calendar  # precisa de pip install tkcalendar

# --- DB setup ---
DB_PATH = "hospital.db"
try:
    import db as dbmod
    if hasattr(dbmod, "DB_NAME"):
        DB_PATH = dbmod.DB_NAME
    if hasattr(dbmod, "criar_tabelas"):
        dbmod.criar_tabelas()
except Exception:
    pass


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def check_password(stored: str, provided: str) -> bool:
    """Permite login com password simples ou hash sha256"""
    if not stored:
        return False
    if stored == provided:
        return True
    try:
        return stored == hashlib.sha256(provided.encode()).hexdigest()
    except Exception:
        return False


# ---------- GUI ----------
class HospitalGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🏥 Sistema Hospitalar")
        self.geometry("1100x700")
        self.configure(bg="#2b2b2b")
        try:
            self.iconbitmap("hospital.ico")  # opcional: ficheiro hospital.ico na pasta
        except Exception:
            pass

        self.user = None

        # aplicar tema escuro ttk
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TLabel", background="#2b2b2b", foreground="white", font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=10)
        style.map("TButton",
                  background=[("active", "#3c3f41"), ("!active", "#3c3f41")],
                  foreground=[("active", "white")])
        style.configure("Treeview", background="#1e1e1e", foreground="white", fieldbackground="#1e1e1e")
        style.map("Treeview", background=[("selected", "#3c3f41")])

        self._build_login()

    # --------- Login ----------
    def _build_login(self):
        for w in self.winfo_children():
            w.destroy()
        frm = ttk.Frame(self, padding=30)
        frm.pack(expand=True)

        ttk.Label(frm, text="🔑 Login", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=12)
        ttk.Label(frm, text="Utilizador:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        ttk.Label(frm, text="Senha:").grid(row=2, column=0, sticky="e", padx=6, pady=6)

        ent_user = ttk.Entry(frm, width=30)
        ent_pass = ttk.Entry(frm, width=30, show="*")
        ent_user.grid(row=1, column=1, padx=6, pady=6)
        ent_pass.grid(row=2, column=1, padx=6, pady=6)

        def do_login():
            username = ent_user.get().strip()
            password = ent_pass.get().strip()
            if not username or not password:
                messagebox.showwarning("Login", "Preencha utilizador e senha.")
                return
            row = None
            with get_conn() as conn:
                try:
                    cur = conn.execute("SELECT * FROM utilizadores WHERE email=? OR nome=?", (username, username))
                    row = cur.fetchone()
                except Exception:
                    row = None
            if row:
                stored = row["password"] if "password" in row.keys() else ""
                if check_password(stored, password):
                    self.user = dict(row)
                    messagebox.showinfo("Login", f"Bem-vindo(a), {self.user.get('nome')}")
                    self._build_main()
                    return
            messagebox.showerror("Login", "Credenciais inválidas.")

        ttk.Button(frm, text="Entrar", command=do_login).grid(row=3, column=0, columnspan=2, pady=12)

    # --------- Main Menu ----------
    def _build_main(self):
        for w in self.winfo_children():
            w.destroy()

        nome_util = self.user.get("nome", "") if self.user else ""
        perfil = self.user.get("perfil", "") if self.user else ""
        lbl = ttk.Label(self,
                        text=f"👤 Utilizador: {nome_util}    Perfil: {perfil}",
                        padding=15, font=("Segoe UI", 12, "bold"))
        lbl.pack(anchor="w")

        frm = ttk.Frame(self, padding=20)
        frm.pack(expand=True)

        btn_opts = {"width": 30, "style": "TButton"}
        limitado = (perfil == "funcionario")

        ttk.Button(frm, text="👥 Pacientes", command=self.view_patients, **btn_opts).pack(pady=10)
        if not limitado:  # só admin vê gestão de médicos
            ttk.Button(frm, text="🩺 Médicos", command=self.view_doctors, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="📅 Agendar Consulta", command=self.view_schedule, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="📋 Consultas", command=self.view_appointments, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="📆 Calendário de Consultas", command=self.view_calendar, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="💳 Pagamentos", command=self.view_payments, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="📊 Relatórios", command=self.view_reports, **btn_opts).pack(pady=10)
        if not limitado:
            ttk.Button(frm, text="📤 Exportar", command=self.do_export, **btn_opts).pack(pady=10)
        ttk.Button(frm, text="🚪 Logout", command=self.logout, **btn_opts).pack(pady=10)

    def logout(self):
        self.user = None
        self._build_login()

    # --------- Pacientes ----------
    def view_patients(self):
        win = tk.Toplevel(self)
        win.title("Pacientes")
        win.geometry("900x450")
        win.configure(bg="#2b2b2b")
        cols = ("id", "nome", "data_nascimento", "contacto", "email")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=140)
        tree.pack(fill="both", expand=True)

        def refresh():
            for i in tree.get_children():
                tree.delete(i)
            with get_conn() as conn:
                rows = conn.execute("SELECT id, nome, data_nascimento, contacto, email FROM pacientes").fetchall()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        def add():
            popup = self.simple_form(["Nome", "NIF", "Data Nasc (YYYY-MM-DD)", "Telefone", "Email"])
            if not popup:
                return
            nome, nif, data_nasc, tel, email = popup
            with get_conn() as conn:
                conn.execute("INSERT INTO pacientes (nome, nif, data_nascimento, contacto, email) VALUES (?,?,?,?,?)",
                             (nome, nif, data_nasc, tel, email))
            refresh()

        def edit():
            sel = tree.selection()
            if not sel:
                return
            vals = tree.item(sel[0])["values"]
            pid = vals[0]
            popup = self.simple_form(["Nome", "NIF", "Data Nasc", "Telefone", "Email"], defaults=vals[1:])
            if not popup:
                return
            nome, nif, data_nasc, tel, email = popup
            with get_conn() as conn:
                conn.execute("UPDATE pacientes SET nome=?, nif=?, data_nascimento=?, contacto=?, email=? WHERE id=?",
                             (nome, nif, data_nasc, tel, email, pid))
            refresh()

        def delete():
            sel = tree.selection()
            if not sel:
                return
            pid = tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Eliminar", "Confirmar eliminação?"):
                return
            with get_conn() as conn:
                conn.execute("DELETE FROM pacientes WHERE id=?", (pid,))
            refresh()

        frm = ttk.Frame(win)
        frm.pack(fill="x")
        ttk.Button(frm, text="Adicionar", command=add).pack(side="left", padx=4, pady=6)
        ttk.Button(frm, text="Editar", command=edit).pack(side="left", padx=4)
        ttk.Button(frm, text="Eliminar", command=delete).pack(side="left", padx=4)
        ttk.Button(frm, text="Atualizar", command=refresh).pack(side="left", padx=4)
        refresh()

    # --------- Médicos ----------
    def view_doctors(self):
        win = tk.Toplevel(self)
        win.title("Médicos")
        win.geometry("800x420")
        win.configure(bg="#2b2b2b")
        cols = ("id", "nome", "especialidade", "horario")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=150)
        tree.pack(fill="both", expand=True)

        def refresh():
            for i in tree.get_children():
                tree.delete(i)
            with get_conn() as conn:
                rows = conn.execute("SELECT id, nome, especialidade, horario FROM medicos").fetchall()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        def add():
            popup = self.simple_form(["Nome", "Especialidade", "Horário"])
            if not popup:
                return
            nome, esp, hor = popup
            with get_conn() as conn:
                conn.execute("INSERT INTO medicos (nome, especialidade, horario) VALUES (?,?,?)", (nome, esp, hor))
            refresh()

        def edit():
            sel = tree.selection()
            if not sel:
                return
            vals = tree.item(sel[0])["values"]
            mid = vals[0]
            popup = self.simple_form(["Nome", "Especialidade", "Horário"], defaults=vals[1:])
            if not popup:
                return
            nome, esp, hor = popup
            with get_conn() as conn:
                conn.execute("UPDATE medicos SET nome=?, especialidade=?, horario=? WHERE id=?", (nome, esp, hor, mid))
            refresh()

        def delete():
            sel = tree.selection()
            if not sel:
                return
            mid = tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Eliminar", "Confirma eliminação?"):
                return
            with get_conn() as conn:
                conn.execute("DELETE FROM medicos WHERE id=?", (mid,))
            refresh()

        frm = ttk.Frame(win)
        frm.pack(fill="x")
        ttk.Button(frm, text="Adicionar", command=add).pack(side="left", padx=4)
        ttk.Button(frm, text="Editar", command=edit).pack(side="left", padx=4)
        ttk.Button(frm, text="Eliminar", command=delete).pack(side="left", padx=4)
        ttk.Button(frm, text="Atualizar", command=refresh).pack(side="left", padx=4)
        refresh()

    # Consultas 
    def view_schedule(self):
        win = tk.Toplevel(self)
        win.title("Agendar Consulta")
        win.geometry("480x320")
        win.configure(bg="#2b2b2b")

        labels = ["ID Paciente", "ID Médico", "Data (YYYY-MM-DD)", "Hora (HH:MM)", "Custo (€)"]
        entries = []
        for i, l in enumerate(labels):
            ttk.Label(win, text=l).grid(row=i, column=0, sticky="e", padx=6, pady=6)
            e = ttk.Entry(win, width=30)
            e.grid(row=i, column=1, padx=6, pady=6)
            entries.append(e)

        def do_schedule():
            try:
                pid = int(entries[0].get())
                mid = int(entries[1].get())
                data = entries[2].get().strip()
                hora = entries[3].get().strip()
                custo_text = entries[4].get().strip()
                custo = float(custo_text) if custo_text else 0.0
                with get_conn() as conn:
                    conn.execute("INSERT INTO consultas (paciente_id, medico_id, data, hora, custo) VALUES (?,?,?,?,?)",
                                 (pid, mid, data, hora, custo))
                messagebox.showinfo("Sucesso", "Consulta agendada com sucesso.")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ttk.Button(win, text="Agendar", command=do_schedule).grid(row=len(labels), column=0, columnspan=2, pady=12)

    def view_appointments(self):
        win = tk.Toplevel(self)
        win.title("Consultas")
        win.geometry("1000x450")
        win.configure(bg="#2b2b2b")
        cols = ("id", "paciente", "medico", "especialidade", "data", "hora", "custo")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120)
        tree.pack(fill="both", expand=True)

        def refresh():
            for i in tree.get_children():
                tree.delete(i)
            with get_conn() as conn:
                rows = conn.execute("""
                    SELECT c.id, p.nome, m.nome, m.especialidade, c.data, c.hora, c.custo
                    FROM consultas c
                    JOIN pacientes p ON p.id=c.paciente_id
                    JOIN medicos m ON m.id=c.medico_id
                """).fetchall()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        ttk.Button(win, text="Atualizar", command=refresh).pack(pady=6)
        refresh()

    # --------- Calendário de Consultas ----------
    def view_calendar(self):
        win = tk.Toplevel(self)
        win.title("Calendário de Consultas")
        win.geometry("600x500")
        win.configure(bg="#2b2b2b")

        cal = Calendar(win, selectmode="day", date_pattern="yyyy-mm-dd")
        cal.pack(pady=20)

        cols = ("id", "paciente", "medico", "hora", "custo")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=120)
        tree.pack(fill="both", expand=True)

        def mostrar_consultas():
            data = cal.get_date()
            for i in tree.get_children():
                tree.delete(i)
            with get_conn() as conn:
                rows = conn.execute("""
                    SELECT c.id, p.nome, m.nome, c.hora, c.custo
                    FROM consultas c
                    JOIN pacientes p ON p.id=c.paciente_id
                    JOIN medicos m ON m.id=c.medico_id
                    WHERE c.data=?
                """, (data,)).fetchall()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        ttk.Button(win, text="Mostrar Consultas", command=mostrar_consultas).pack(pady=8)

    # --------- Pagamentos ----------
    def view_payments(self):
        win = tk.Toplevel(self)
        win.title("Pagamentos")
        win.geometry("900x450")
        win.configure(bg="#2b2b2b")
        cols = ("id", "consulta_id", "valor", "status", "data_pagamento", "metodo")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=130)
        tree.pack(fill="both", expand=True)

        def refresh():
            for i in tree.get_children():
                tree.delete(i)
            with get_conn() as conn:
                rows = conn.execute("SELECT id, consulta_id, valor, status, data_pagamento, metodo FROM pagamentos").fetchall()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        def add():
            try:
                cid = simpledialog.askinteger("Consulta", "ID da consulta:")
                valor = simpledialog.askfloat("Valor", "Valor a pagar:")
                metodo = simpledialog.askstring("Método", "Método (MBWAY, cartão, dinheiro):")
                with get_conn() as conn:
                    conn.execute("INSERT INTO pagamentos (consulta_id, valor, metodo, status) VALUES (?,?,?, 'pendente')",
                                 (cid, valor, metodo))
                refresh()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        def marcar_pago():
            sel = tree.selection()
            if not sel:
                return
            pid = tree.item(sel[0])["values"][0]
            with get_conn() as conn:
                conn.execute("UPDATE pagamentos SET status='pago', data_pagamento=? WHERE id=?",
                             (datetime.now().strftime("%Y-%m-%d %H:%M"), pid))
            refresh()

        frm = ttk.Frame(win)
        frm.pack(fill="x", pady=6)
        ttk.Button(frm, text="Adicionar Pagamento", command=add).pack(side="left", padx=4)
        ttk.Button(frm, text="Marcar como Pago", command=marcar_pago).pack(side="left", padx=4)
        ttk.Button(frm, text="Atualizar", command=refresh).pack(side="left", padx=4)
        refresh()

    # --------- Export ----------
    def do_export(self):
        try:
            import pandas as pd
        except Exception:
            messagebox.showerror("Export", "Necessário instalar pandas e openpyxl")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx")
        if not path:
            return
        with get_conn() as conn:
            try:
                dfp = conn.execute("SELECT * FROM pacientes").fetchall()
                dfa = conn.execute("SELECT * FROM consultas").fetchall()
                dfpay = conn.execute("SELECT * FROM pagamentos").fetchall()
                pd.DataFrame([dict(r) for r in dfp]).to_excel(path.replace(".xlsx", "_pacientes.xlsx"))
                pd.DataFrame([dict(r) for r in dfa]).to_excel(path.replace(".xlsx", "_consultas.xlsx"))
                pd.DataFrame([dict(r) for r in dfpay]).to_excel(path.replace(".xlsx", "_pagamentos.xlsx"))
                messagebox.showinfo("Export", "Exportação concluída.")
            except Exception as e:
                messagebox.showerror("Export", str(e))

    # --------- Relatórios ----------
    def view_reports(self):
        win = tk.Toplevel(self)
        win.title("Relatórios")
        win.geometry("600x400")
        win.configure(bg="#2b2b2b")
        txt = tk.Text(win, bg="#1e1e1e", fg="white")
        txt.pack(fill="both", expand=True)
        with get_conn() as conn:
            rows = conn.execute("SELECT data FROM consultas").fetchall()
            meses = {}
            for r in rows:
                if r["data"]:
                    k = r["data"][:7]
                    meses[k] = meses.get(k, 0) + 1
        txt.insert("end", "Consultas por mês:\n")
        for k, v in sorted(meses.items()):
            txt.insert("end", f"{k}: {v}\n")

    def simple_form(self, fields, defaults=None):
        dlg = tk.Toplevel(self)
        dlg.title("Formulário")
        dlg.configure(bg="#2b2b2b")
        dlg.grab_set()
        entries = []
        for i, f in enumerate(fields):
            ttk.Label(dlg, text=f).grid(row=i, column=0, padx=6, pady=6)
            e = ttk.Entry(dlg, width=40)
            e.grid(row=i, column=1, padx=6, pady=6)
            if defaults and i < len(defaults):
                e.insert(0, str(defaults[i]))
            entries.append(e)
        result = {"ok": False, "values": None}

        def on_ok():
            result["values"] = [e.get() for e in entries]
            result["ok"] = True
            dlg.destroy()

        def on_cancel():
            dlg.destroy()

        ttk.Button(dlg, text="OK", command=on_ok).grid(row=len(fields), column=0, pady=8)
        ttk.Button(dlg, text="Cancelar", command=on_cancel).grid(row=len(fields), column=1, pady=8)
        self.wait_window(dlg)
        return result["values"] if result["ok"] else None


def main():
    app = HospitalGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
