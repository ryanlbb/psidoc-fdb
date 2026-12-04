DELETE FROM pagamento
 WHERE agendamento_id = %(agendamento_id)s
RETURNING id
