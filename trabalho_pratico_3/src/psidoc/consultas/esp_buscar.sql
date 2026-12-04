SELECT id, nome
  FROM especialidade
 WHERE {where}
 ORDER BY nome, id
 LIMIT %(lim)s OFFSET %(off)s
