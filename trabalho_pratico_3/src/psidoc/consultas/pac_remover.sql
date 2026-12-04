DELETE FROM paciente
 WHERE id = %(id)s
RETURNING id
