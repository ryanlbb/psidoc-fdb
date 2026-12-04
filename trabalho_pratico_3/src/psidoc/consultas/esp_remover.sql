DELETE FROM especialidade
 WHERE id = %(id)s
RETURNING id
