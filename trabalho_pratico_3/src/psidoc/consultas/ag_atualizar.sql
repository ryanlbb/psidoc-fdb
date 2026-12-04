UPDATE agendamento
   SET {sets}
 WHERE id = %(id)s
RETURNING id
