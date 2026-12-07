-- trava a linha do paciente pra nao deixar dois agendamentos concorrentes no mesmo horario
SELECT id, esta_ativo
  FROM paciente
 WHERE id = %(id)s
   FOR UPDATE
