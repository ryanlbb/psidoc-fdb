SELECT COUNT(*)
  FROM pagamento pg
  JOIN agendamento a ON a.id = pg.agendamento_id
 WHERE a.paciente_id = %(paciente_id)s
   AND pg.status_pagamento = 'ATRASADO'
