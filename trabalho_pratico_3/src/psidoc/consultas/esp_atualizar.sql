UPDATE especialidade
   SET {sets}
 WHERE id = %(id)s
RETURNING id, nome
