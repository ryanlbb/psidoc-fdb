-- gera o pagamento PENDENTE junto com o agendamento na mesma transacao
INSERT INTO pagamento (
    agendamento_id, forma_pagamento, status_pagamento, quantidade_parcelas
)
VALUES (
    %(agendamento_id)s, %(forma_pagamento)s, 'PENDENTE', %(quantidade_parcelas)s
)
RETURNING id
