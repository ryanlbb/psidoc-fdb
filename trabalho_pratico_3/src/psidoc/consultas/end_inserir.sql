INSERT INTO endereco (logradouro, numero, complemento, bairro, municipio, estado, cep)
VALUES (%(logradouro)s, %(numero)s, %(complemento)s, %(bairro)s,
        %(municipio)s, %(estado)s, %(cep)s)
RETURNING id, logradouro, numero, complemento, bairro, municipio, estado, cep
