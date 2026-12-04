-- Relatório 4 (Consulta 4 do TP2): taxa percentual de faltas por psicólogo.
SELECT up.id                                                 AS psicologo_id,
       up.nome                                               AS psicologo,
       COUNT(*)                                              AS sessoes_registradas,
       COUNT(*) FILTER (WHERE s.status_presenca = 'AUSENTE') AS faltas,
       ROUND(
           100.0 * COUNT(*) FILTER (WHERE s.status_presenca = 'AUSENTE') / COUNT(*),
           1
       )                                                     AS percentual_faltas
  FROM sessao_atendimento s
  JOIN agendamento a ON a.id = s.agendamento_id
  JOIN vinculo_especialidade_psicologo vep ON vep.id = a.vinculo_especialidade_id
  JOIN usuario up ON up.id = vep.psicologo_id
 GROUP BY up.id, up.nome
HAVING COUNT(*) >= %(min_sessoes)s
 ORDER BY percentual_faltas DESC, sessoes_registradas DESC, up.nome
