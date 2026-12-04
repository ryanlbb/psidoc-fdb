SELECT a.id,
       a.paciente_id,
       a.disponibilidade_id,
       a.vinculo_especialidade_id,
       a.data_agendamento,
       a.hora_inicio,
       a.hora_fim,
       a.status_agendamento::TEXT AS status_agendamento,
       pg.status_pagamento::TEXT  AS status_pagamento
  FROM agendamento a
  LEFT JOIN pagamento pg ON pg.agendamento_id = a.id
 WHERE a.id = %(id)s
   FOR UPDATE OF a
