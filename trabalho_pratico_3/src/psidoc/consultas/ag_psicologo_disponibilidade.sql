-- trava o psicologo da janela (sempre depois do paciente pra evitar deadlock)
SELECT u.id, u.esta_ativo
  FROM disponibilidade_agenda d
  JOIN usuario u ON u.id = d.psicologo_id
 WHERE d.id = %(disponibilidade_id)s
   FOR NO KEY UPDATE OF u
