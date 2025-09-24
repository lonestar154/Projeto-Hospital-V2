class Pagamento:
    def __init__(self, id_pagamento, consulta, valor, data_pagamento, metodo):
        self.id_pagamento = id_pagamento
        self.consulta = consulta
        self.valor = valor
        self.data_pagamento = data_pagamento
        self.metodo = metodo 

    def __str__(self):
        return f"Pagamento({self.id_pagamento}) - {self.valor}€ via {self.metodo}"