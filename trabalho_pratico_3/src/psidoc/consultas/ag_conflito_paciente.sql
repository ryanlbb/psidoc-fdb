SELECT 1
  FROM agendamento
 WHERE paciente_id = %(paciente_id)s
   AND data_agendamento = %(data_agendamento)s
   AND status_agendamento <> 'CANCELADO'
   AND id <> COALESCE(%(ignorar_id)s::BIGINT, -1)
   AND hora_inicio < %(hora_fim)s
   AND hora_fim > %(hora_inicio)s
 LIMIT 1
