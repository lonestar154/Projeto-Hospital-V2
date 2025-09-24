from models.medico import Medico

class MedicoService:
    def __init__(self):
        self.medicos = []

    def adicionar_medico(self, id_medico, nome, especialidade, horario):
        medico = Medico(id_medico, nome, especialidade, horario)
        self.medicos.append(medico)
        return medico

    def listar_medicos(self):
        return self.medicos

    def procurar_medico(self, id_medico):
        for m in self.medicos:
            if m.id_medico == id_medico:
                return m
        return None

    def editar_medico(self, id_medico, nome=None, especialidade=None, horario=None):
        medico = self.procurar_medico(id_medico)
        if medico:
            if nome: medico.nome = nome
            if especialidade: medico.especialidade = especialidade
            if horario: medico.horario = horario
            return medico
        return None

    def remover_medico(self, id_medico):
        medico = self.procurar_medico(id_medico)
        if medico:
            self.medicos.remove(medico)
            return True
        return False