SELECT 1
  FROM agendamento a
  JOIN disponibilidade_agenda d ON d.id = a.disponibilidade_id
 WHERE d.psicologo_id = %(psicologo_id)s
   AND a.data_agendamento = %(data_agendamento)s
   AND a.status_agendamento <> 'CANCELADO'
   AND a.id <> COALESCE(%(ignorar_id)s::BIGINT, -1)
   AND a.hora_inicio < %(hora_fim)s
   AND a.hora_fim > %(hora_inicio)s
 LIMIT 1
