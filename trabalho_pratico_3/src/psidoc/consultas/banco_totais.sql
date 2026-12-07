SELECT (SELECT count(*) FROM paciente) AS pacientes,
       (SELECT count(*) FROM psicologo) AS psicologos,
       (SELECT count(*) FROM agendamento) AS agendamentos
