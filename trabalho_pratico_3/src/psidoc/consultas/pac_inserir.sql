INSERT INTO paciente (
    endereco_id, nome, data_nascimento, telefone, cpf, esta_ativo, genero
)
VALUES (
    %(endereco_id)s, %(nome)s, %(data_nascimento)s, %(telefone)s,
    %(cpf)s, %(esta_ativo)s, %(genero)s
)
RETURNING id, endereco_id, nome, data_nascimento, telefone, cpf, esta_ativo, genero::TEXT AS genero
