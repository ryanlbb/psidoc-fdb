-- Relatório 1 (Consulta 1 do TP2): faturamento e sessões por psicólogo.
-- Usa LEFT JOIN, GROUP BY e HAVING: com min_agendamentos = 0 preserva até psicólogos sem consultas.
SELECT ps.usuario_id                                                               AS psicologo_id,
       u.nome                                                                      AS psicologo,
       ps.numero_crp,
       COUNT(a.id)                                                                 AS total_agendamentos,
       COUNT(a.id) FILTER (WHERE a.status_agendamento = 'CONCLUIDO')               AS sessoes_concluidas,
       COALESCE(SUM(a.valor_cobrado) FILTER (WHERE pg.status_pagamento = 'PAGO'), 0)
                                                                                   AS receita_recebida,
       COALESCE(
           SUM(a.valor_cobrado) FILTER (WHERE pg.status_pagamento IN ('PENDENTE', 'ATRASADO')),
           0
       )                                                                           AS receita_a_receber
  FROM psicologo ps
  JOIN usuario u ON u.id = ps.usuario_id
  LEFT JOIN vinculo_especialidade_psicologo vep ON vep.psicologo_id = ps.usuario_id
  LEFT JOIN agendamento a
         ON a.vinculo_especialidade_id = vep.id
        AND a.status_agendamento <> 'CANCELADO'
  LEFT JOIN pagamento pg ON pg.agendamento_id = a.id
 GROUP BY ps.usuario_id, u.nome, ps.numero_crp
HAVING COUNT(a.id) >= %(min_agendamentos)s
 ORDER BY receita_recebida DESC, u.nome
