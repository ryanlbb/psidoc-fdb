-- Relatório 5 (Consulta 5 do TP2): pacientes com débito acima da média geral da clínica.
SELECT p.id                    AS paciente_id,
       p.nome                  AS paciente,
       COUNT(*)                AS cobrancas_em_aberto,
       SUM(a.valor_cobrado)    AS total_devido,
       MIN(a.data_agendamento) AS sessao_mais_antiga
  FROM paciente p
  JOIN agendamento a ON a.paciente_id = p.id
  JOIN pagamento pg ON pg.agendamento_id = a.id
 WHERE pg.status_pagamento IN ('PENDENTE', 'ATRASADO')
 GROUP BY p.id, p.nome
HAVING SUM(a.valor_cobrado) > (
    SELECT AVG(divida.total)
      FROM (
          SELECT SUM(a2.valor_cobrado) AS total
            FROM agendamento a2
            JOIN pagamento pg2 ON pg2.agendamento_id = a2.id
           WHERE pg2.status_pagamento IN ('PENDENTE', 'ATRASADO')
           GROUP BY a2.paciente_id
      ) AS divida
)
 ORDER BY total_devido DESC, p.nome
