from models.consulta import Consulta

class ConsultaService:
    def __init__(self):
        self.consultas = []

    def agendar_consulta(self, id_consulta, paciente, medico, data, hora, preco):
        # Impedir sobreposição de consultas
        for c in self.consultas:
            if c.medico.id_medico == medico.id_medico and c.data == data and c.hora == hora:
                raise ValueError("Já existe uma consulta para este médico neste horário!")
        consulta = Consulta(id_consulta, paciente, medico, data, hora, preco)
        self.consultas.append(consulta)
        return consulta

    def listar_consultas(self):
        return self.consultas

    def procurar_consulta(self, id_consulta):
        for c in self.consultas:
            if c.id_consulta == id_consulta:
                return c
        return None

    def cancelar_consulta(self, id_consulta):
        consulta = self.procurar_consulta(id_consulta)
        if consulta:
            self.consultas.remove(consulta)
            return True
        return False