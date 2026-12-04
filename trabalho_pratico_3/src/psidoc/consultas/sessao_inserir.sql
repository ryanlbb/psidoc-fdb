INSERT INTO sessao_atendimento (
    agendamento_id, inicio_real, fim_real, status_presenca, justificativa_falta
)
VALUES (
    %(agendamento_id)s, %(inicio_real)s, %(fim_real)s,
    %(status_presenca)s, %(justificativa_falta)s
)
RETURNING id
