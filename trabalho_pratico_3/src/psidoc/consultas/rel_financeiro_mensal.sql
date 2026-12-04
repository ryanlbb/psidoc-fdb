-- Relatório 10 (Consulta 10 do TP2 + Visão v_financeiro_mensal_psicologo):
-- fechamento financeiro mensal por psicólogo com número de CRP.
SELECT to_char(f.mes_referencia, 'YYYY-MM') AS mes,
       f.psicologo_id,
       f.psicologo,
       p.numero_crp,
       f.sessoes_concluidas,
       f.sessoes_canceladas,
       f.valor_recebido,
       (f.valor_pendente + f.valor_atrasado) AS total_a_receber,
       f.ticket_medio,
       f.percentual_recebido
  FROM v_financeiro_mensal_psicologo f
  JOIN psicologo p ON p.usuario_id = f.psicologo_id
 WHERE (f.valor_recebido > 0 OR f.valor_atrasado > 0 OR f.valor_pendente > 0)
   AND (%(mes)s::TEXT IS NULL OR to_char(f.mes_referencia, 'YYYY-MM') = %(mes)s::TEXT)
 ORDER BY f.mes_referencia DESC, f.valor_recebido DESC, total_a_receber DESC, f.psicologo
