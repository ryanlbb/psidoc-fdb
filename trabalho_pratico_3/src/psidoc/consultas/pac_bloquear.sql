SELECT id, esta_ativo
  FROM paciente
 WHERE id = %(id)s
   FOR UPDATE
