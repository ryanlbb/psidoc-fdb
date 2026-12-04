DELETE FROM agendamento
 WHERE id = %(id)s
RETURNING id
