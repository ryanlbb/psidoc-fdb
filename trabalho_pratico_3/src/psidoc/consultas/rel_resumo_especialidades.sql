-- Relatório 9 (Consulta 9 do TP2 + Visão v_agenda_detalhada):
-- resumo de atendimentos e receita por especialidade com LEFT JOIN, GROUP BY e HAVING.
-- Com min_agendamentos = 0 inclui especialidades sem nenhum agendamento (ex.: Social, Organizacional).
SELECT e.id                                                                            AS especialidade_id,
       e.nome                                                                          AS especialidade,
       COUNT(v.agendamento_id)                                                         AS total_agendamentos,
       COUNT(v.agendamento_id) FILTER (WHERE v.status_agendamento = 'CONCLUIDO')       AS concluidos,
       COUNT(v.agendamento_id) FILTER (
           WHERE v.status_presenca = 'PRESENTE' AND NOT v.possui_evolucao
       )                                                                               AS presentes_sem_evolucao,
       COALESCE(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento = 'PAGO'), 0)    AS receita_paga,
       COALESCE(
           SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento IN ('PENDENTE', 'ATRASADO')),
           0
       )                                                                               AS receita_em_aberto
  FROM especialidade e
  LEFT JOIN v_agenda_detalhada v ON v.especialidade_id = e.id
 GROUP BY e.id, e.nome
HAVING COUNT(v.agendamento_id) >= %(min_agendamentos)s
 ORDER BY total_agendamentos DESC, e.nome
