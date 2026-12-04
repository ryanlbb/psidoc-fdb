UPDATE endereco
   SET {sets}
 WHERE id = %(id)s
RETURNING id, logradouro, numero, complemento, bairro, municipio, estado, cep
