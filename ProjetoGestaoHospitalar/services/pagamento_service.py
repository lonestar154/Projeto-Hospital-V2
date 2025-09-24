from models.pagamento import Pagamento

class PagamentoService:
    def __init__(self):
        self.pagamentos = []

    def registar_pagamento(self, id_pagamento, consulta, valor, data_pagamento, metodo):
        pagamento = Pagamento(id_pagamento, consulta, valor, data_pagamento, metodo)
        self.pagamentos.append(pagamento)
        return pagamento

    def listar_pagamentos(self):
        return self.pagamentos