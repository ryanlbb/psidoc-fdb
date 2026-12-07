-- busca paciente pelo cpf (ja sem pontos e traco)
SELECT id, endereco_id, nome, data_nascimento, telefone, cpf, esta_ativo, genero::TEXT AS genero
  FROM paciente
 WHERE cpf = %(cpf)s
