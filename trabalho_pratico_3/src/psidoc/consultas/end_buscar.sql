SELECT id, logradouro, numero, complemento, bairro, municipio, estado, cep
  FROM endereco
 WHERE {where}
 ORDER BY municipio, logradouro, id
 LIMIT %(lim)s OFFSET %(off)s
