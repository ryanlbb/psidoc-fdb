SELECT id, logradouro, numero, complemento, bairro, municipio, estado, cep
  FROM endereco
 WHERE (%(municipio)s::TEXT IS NULL OR municipio ILIKE %(municipio)s)
   AND (%(estado)s::TEXT IS NULL OR estado = %(estado)s)
   AND (%(bairro)s::TEXT IS NULL OR bairro ILIKE %(bairro)s)
 ORDER BY municipio, logradouro, id
 LIMIT %(lim)s OFFSET %(off)s
