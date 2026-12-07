-- busca especialidades por nome (se informado) com paginacao
SELECT id, nome
  FROM especialidade
 WHERE (%(nome)s::TEXT IS NULL OR nome ILIKE %(nome)s)
 ORDER BY nome, id
 LIMIT %(lim)s OFFSET %(off)s
