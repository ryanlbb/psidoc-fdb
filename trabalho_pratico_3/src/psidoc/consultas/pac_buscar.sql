SELECT id, cpf, nome, data_nascimento, telefone, esta_ativo,
       genero, municipio, estado, status_prontuario
  FROM v_paciente_detalhado
 WHERE {where}
 ORDER BY nome, id
 LIMIT %(lim)s OFFSET %(off)s
