UPDATE pagamento
   SET status_pagamento = 'PAGO',
       data_pagamento   = NOW()
 WHERE agendamento_id = %(agendamento_id)s
RETURNING status_pagamento::TEXT
