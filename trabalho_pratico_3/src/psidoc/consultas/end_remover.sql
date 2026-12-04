DELETE FROM endereco
 WHERE id = %(id)s
RETURNING id
