SELECT agendamento_id, data_agendamento, dia_semana, hora_inicio, hora_fim,
       status_agendamento, cancelado_em, paciente_id, paciente_cpf, paciente,
       psicologo_id, psicologo, numero_crp, especialidade_id, especialidade,
       disponibilidade_id, vinculo_especialidade_id, valor_cobrado,
       sessao_id, status_presenca, possui_evolucao,
       pagamento_id, forma_pagamento, status_pagamento, quantidade_parcelas, data_pagamento
  FROM v_agenda_detalhada
 WHERE {where}
 ORDER BY data_agendamento DESC, hora_inicio, agendamento_id
 LIMIT %(lim)s OFFSET %(off)s
