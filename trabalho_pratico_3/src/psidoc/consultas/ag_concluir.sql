UPDATE agendamento
   SET status_agendamento = 'CONCLUIDO'
 WHERE id = %(id)s
RETURNING id
