-- Relatório 2 (Consulta 2 do TP2): pacientes sem prontuário aberto (anti-join com LEFT JOIN).
SELECT p.id,
       p.nome,
       p.telefone,
       p.esta_ativo,
       e.municipio
  FROM paciente p
  JOIN endereco e ON e.id = p.endereco_id
  LEFT JOIN prontuario pr ON pr.paciente_id = p.id
 WHERE pr.id IS NULL
   AND (%(municipio)s::TEXT IS NULL OR e.municipio ILIKE %(municipio)s)
 ORDER BY p.nome, p.id
