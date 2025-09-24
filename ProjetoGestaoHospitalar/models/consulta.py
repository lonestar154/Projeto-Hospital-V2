class Consulta:
    def __init__(self, id_consulta, paciente, medico, data, hora, preco):
        self.id_consulta = id_consulta
        self.paciente = paciente
        self.medico = medico
        self.data = data
        self.hora = hora
        self.preco = preco

    def __str__(self):
        return f"Consulta({self.id_consulta}) - {self.data} {self.hora} | {self.paciente.nome} com {self.medico.nome}"