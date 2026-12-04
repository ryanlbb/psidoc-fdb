SELECT id, logradouro, numero, complemento, bairro, municipio, estado, cep
  FROM endereco
 WHERE id = %(id)s
