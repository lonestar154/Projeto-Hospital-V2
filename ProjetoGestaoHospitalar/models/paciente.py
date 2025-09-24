class Paciente:
    def __init__(self, id_paciente, nome, idade, email, telefone):
        self.id_paciente = id_paciente
        self.nome = nome
        self.idade = idade
        self.email = email
        self.telefone = telefone

    def __str__(self):
        return f"Paciente({self.id_paciente}): {self.nome}, {self.idade} anos"