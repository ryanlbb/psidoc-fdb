INSERT INTO evolucao_psicologica (sessao_id, texto_evolucao)
VALUES (%(sessao_id)s, %(texto_evolucao)s)
RETURNING id
