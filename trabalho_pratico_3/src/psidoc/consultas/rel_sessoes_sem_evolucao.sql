-- Relatório 3 (Consulta 3 do TP2): sessões realizadas pendentes de evolução clínica.
SELECT s.id               AS sessao_id,
       up.nome            AS psicologo,
       pac.nome           AS paciente,
       a.data_agendamento AS data_sessao,
       s.inicio_real
  FROM sessao_atendimento s
  JOIN agendamento a ON a.id = s.agendamento_id
  JOIN paciente pac ON pac.id = a.paciente_id
  JOIN vinculo_especialidade_psicologo vep ON vep.id = a.vinculo_especialidade_id
  JOIN usuario up ON up.id = vep.psicologo_id
  LEFT JOIN evolucao_psicologica ev ON ev.sessao_id = s.id
 WHERE s.status_presenca = 'PRESENTE'
   AND ev.id IS NULL
   AND (%(psicologo_id)s::BIGINT IS NULL OR up.id = %(psicologo_id)s::BIGINT)
 ORDER BY a.data_agendamento, up.nome, s.id
