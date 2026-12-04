-- Visões do sistema PsiDoc (mantendo as duas visões do TP2 e uma visão de apoio para pacientes).

-- Visão de apoio: paciente com município/UF e status do prontuário (para listagem filtrada)
CREATE OR REPLACE VIEW v_paciente_detalhado AS
SELECT p.id,
       p.cpf,
       p.nome,
       p.data_nascimento,
       p.telefone,
       p.esta_ativo,
       p.genero::TEXT AS genero,
       p.endereco_id,
       e.municipio,
       e.estado,
       pr.status::TEXT AS status_prontuario
  FROM paciente p
  JOIN endereco e ON e.id = p.endereco_id
  LEFT JOIN prontuario pr ON pr.paciente_id = p.id;

-- Visão 1 do TP2: agenda completa unindo agendamento, paciente, psicólogo,
-- especialidade, sessão, evolução e pagamento.
CREATE OR REPLACE VIEW v_agenda_detalhada AS
SELECT a.id                         AS agendamento_id,
       a.data_agendamento,
       d.dia_semana::TEXT           AS dia_semana,
       a.hora_inicio,
       a.hora_fim,
       a.status_agendamento::TEXT   AS status_agendamento,
       a.cancelado_em,
       pac.id                       AS paciente_id,
       pac.cpf                      AS paciente_cpf,
       pac.nome                     AS paciente,
       ps.usuario_id                AS psicologo_id,
       up.nome                      AS psicologo,
       ps.numero_crp,
       esp.id                       AS especialidade_id,
       esp.nome                     AS especialidade,
       a.disponibilidade_id,
       a.vinculo_especialidade_id,
       a.valor_cobrado,
       s.id                         AS sessao_id,
       s.status_presenca::TEXT      AS status_presenca,
       (ev.id IS NOT NULL)          AS possui_evolucao,
       pg.id                        AS pagamento_id,
       pg.forma_pagamento::TEXT     AS forma_pagamento,
       pg.status_pagamento::TEXT    AS status_pagamento,
       pg.quantidade_parcelas,
       pg.data_pagamento
  FROM agendamento a
  JOIN paciente pac ON pac.id = a.paciente_id
  JOIN disponibilidade_agenda d ON d.id = a.disponibilidade_id
  JOIN vinculo_especialidade_psicologo vep ON vep.id = a.vinculo_especialidade_id
  JOIN especialidade esp ON esp.id = vep.especialidade_id
  JOIN psicologo ps ON ps.usuario_id = vep.psicologo_id
  JOIN usuario up ON up.id = ps.usuario_id
  LEFT JOIN sessao_atendimento s ON s.agendamento_id = a.id
  LEFT JOIN evolucao_psicologica ev ON ev.sessao_id = s.id
  LEFT JOIN pagamento pg ON pg.agendamento_id = a.id;

COMMENT ON VIEW v_agenda_detalhada IS
    'Agenda completa: agendamento + paciente + psicólogo + especialidade + sessão + evolução + pagamento.';

-- Visão 2 do TP2: fechamento financeiro mensal por psicólogo
CREATE OR REPLACE VIEW v_financeiro_mensal_psicologo AS
SELECT v.psicologo_id,
       v.psicologo,
       date_trunc('month', v.data_agendamento)::DATE                                     AS mes_referencia,
       COUNT(*) FILTER (WHERE v.status_agendamento = 'CONCLUIDO')                        AS sessoes_concluidas,
       COUNT(*) FILTER (WHERE v.status_agendamento = 'CANCELADO')                        AS sessoes_canceladas,
       COALESCE(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento = 'PAGO'), 0)      AS valor_recebido,
       COALESCE(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento = 'PENDENTE'), 0)  AS valor_pendente,
       COALESCE(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento = 'ATRASADO'), 0)  AS valor_atrasado,
       ROUND(AVG(v.valor_cobrado) FILTER (WHERE v.status_agendamento <> 'CANCELADO'), 2) AS ticket_medio,
       ROUND(
           100.0 * COALESCE(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento = 'PAGO'), 0)
           / NULLIF(SUM(v.valor_cobrado) FILTER (WHERE v.status_pagamento IS NOT NULL), 0),
           1
       )                                                                                 AS percentual_recebido
  FROM v_agenda_detalhada v
 GROUP BY v.psicologo_id, v.psicologo, date_trunc('month', v.data_agendamento);

COMMENT ON VIEW v_financeiro_mensal_psicologo IS
    'Fechamento financeiro mensal por psicólogo (recebido, pendente, atrasado, ticket médio).';
