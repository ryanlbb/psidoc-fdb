UPDATE paciente
   SET {sets}
 WHERE id = %(id)s
RETURNING id, endereco_id, nome, data_nascimento, telefone, cpf, esta_ativo, genero::TEXT AS genero
