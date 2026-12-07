-- salva o agendamento como AGENDADO e retorna o id gerado
INSERT INTO agendamento (
    paciente_id, disponibilidade_id, vinculo_especialidade_id,
    valor_cobrado, data_agendamento, hora_inicio, hora_fim, status_agendamento
)
VALUES (
    %(paciente_id)s, %(disponibilidade_id)s, %(vinculo_especialidade_id)s,
    %(valor_cobrado)s, %(data_agendamento)s, %(hora_inicio)s, %(hora_fim)s, 'AGENDADO'
)
RETURNING id
