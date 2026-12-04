-- Relatório 8 (Consulta 8 do TP2): pacientes menores de idade e seus responsáveis legais.
-- Usa LEFT JOIN, GROUP BY e HAVING sobre a contagem de responsáveis.
SELECT p.id                                                         AS paciente_id,
       p.nome                                                       AS paciente,
       EXTRACT(YEAR FROM age(CURRENT_DATE, p.data_nascimento))::INT AS idade,
       COUNT(r.id)                                                  AS qtd_responsaveis,
       COALESCE(
           string_agg(r.nome || ' (' || vpr.parentesco::TEXT || ')', '; ' ORDER BY vpr.parentesco),
           'SEM RESPONSÁVEL CADASTRADO'
       )                                                            AS responsaveis
  FROM paciente p
  LEFT JOIN vinculo_paciente_responsavel vpr ON vpr.paciente_id = p.id
  LEFT JOIN responsavel_legal r ON r.id = vpr.responsavel_id
 WHERE p.data_nascimento > CURRENT_DATE - INTERVAL '18 years'
 GROUP BY p.id, p.nome, p.data_nascimento
HAVING COUNT(r.id) >= %(min_responsaveis)s
 ORDER BY idade, p.nome
