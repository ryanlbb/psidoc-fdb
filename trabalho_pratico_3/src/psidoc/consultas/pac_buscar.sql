SELECT id, cpf, nome, data_nascimento, telefone, esta_ativo,
       genero, municipio, estado, status_prontuario
  FROM v_paciente_detalhado
 WHERE (%(nome)s::TEXT IS NULL OR nome ILIKE %(nome)s)
   AND (%(municipio)s::TEXT IS NULL OR municipio ILIKE %(municipio)s)
   AND (%(genero)s::TEXT IS NULL OR genero = %(genero)s)
   AND (%(esta_ativo)s::BOOLEAN IS NULL OR esta_ativo = %(esta_ativo)s)
 ORDER BY nome, id
 LIMIT %(lim)s OFFSET %(off)s
