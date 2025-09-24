class Medico:
    def __init__(self, id_medico, nome, especialidade, horario):
        self.id_medico = id_medico
        self.nome = nome
        self.especialidade = especialidade
        self.horario = horario  

    def __str__(self):
        return f"Médico({self.id_medico}): {self.nome} - {self.especialidade}"