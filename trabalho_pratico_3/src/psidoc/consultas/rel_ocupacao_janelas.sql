-- Relatório 7 (Consulta 7 do TP2): ocupação das janelas semanais de atendimento.
-- Usa LEFT JOIN, GROUP BY e HAVING: com max_agendamentos = 0 lista janelas totalmente ociosas.
SELECT d.id                                                              AS disponibilidade_id,
       u.nome                                                            AS psicologo,
       d.dia_semana::TEXT                                                AS dia_semana,
       d.janela_hora_inicio                                              AS inicio,
       d.janela_hora_fim                                                 AS fim,
       COUNT(a.id)                                                       AS total_agendamentos,
       COUNT(a.id) FILTER (WHERE a.status_agendamento = 'CONCLUIDO')     AS sessoes_realizadas,
       COUNT(a.id) FILTER (WHERE a.status_agendamento = 'AGENDADO')      AS sessoes_futuras,
       COUNT(a.id) FILTER (WHERE a.status_agendamento = 'CANCELADO')     AS cancelamentos
  FROM disponibilidade_agenda d
  JOIN usuario u ON u.id = d.psicologo_id
  LEFT JOIN agendamento a ON a.disponibilidade_id = d.id
 GROUP BY d.id, u.nome, d.dia_semana, d.janela_hora_inicio, d.janela_hora_fim
HAVING COUNT(a.id) >= %(min_agendamentos)s
   AND (%(max_agendamentos)s::INT IS NULL OR COUNT(a.id) <= %(max_agendamentos)s::INT)
 ORDER BY total_agendamentos, u.nome, d.dia_semana, d.janela_hora_inicio
