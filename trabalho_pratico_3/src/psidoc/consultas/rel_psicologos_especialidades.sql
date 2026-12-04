-- Relatório 6 (Consulta 6 do TP2): psicólogos por especialidades com subqueries e string_agg.
SELECT ps.usuario_id AS psicologo_id,
       u.nome        AS psicologo,
       ps.numero_crp,
       (
           SELECT string_agg(e.nome, ', ' ORDER BY e.nome)
             FROM vinculo_especialidade_psicologo v
             JOIN especialidade e ON e.id = v.especialidade_id
            WHERE v.psicologo_id = ps.usuario_id
       )             AS especialidades
  FROM psicologo ps
  JOIN usuario u ON u.id = ps.usuario_id
 WHERE ps.usuario_id IN (
     SELECT vep.psicologo_id
       FROM vinculo_especialidade_psicologo vep
      WHERE vep.especialidade_id IN (
          SELECT id
            FROM especialidade
           WHERE nome = ANY(%(especialidades)s)
      )
 )
 ORDER BY u.nome
