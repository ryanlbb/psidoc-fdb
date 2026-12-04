UPDATE agendamento
   SET status_agendamento = 'CANCELADO',
       cancelado_em       = NOW()
 WHERE id = %(id)s
RETURNING id
