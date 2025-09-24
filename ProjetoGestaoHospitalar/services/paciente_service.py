from models.paciente import Paciente

class PacienteService:
    def __init__(self):
        self.pacientes = []

    def adicionar_paciente(self, id_paciente, nome, idade, email, telefone):
        paciente = Paciente(id_paciente, nome, idade, email, telefone)
        self.pacientes.append(paciente)
        return paciente

    def listar_pacientes(self):
        return self.pacientes

    def procurar_paciente(self, id_paciente):
        for p in self.pacientes:
            if p.id_paciente == id_paciente:
                return p
        return None

    def editar_paciente(self, id_paciente, nome=None, idade=None, email=None, telefone=None):
        paciente = self.procurar_paciente(id_paciente)
        if paciente:
            if nome: paciente.nome = nome
            if idade: paciente.idade = idade
            if email: paciente.email = email
            if telefone: paciente.telefone = telefone
            return paciente
        return None

    def remover_paciente(self, id_paciente):
        paciente = self.procurar_paciente(id_paciente)
        if paciente:
            self.pacientes.remove(paciente)
            return True
        return False
