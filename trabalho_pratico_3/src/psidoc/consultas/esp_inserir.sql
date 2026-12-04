INSERT INTO especialidade (nome)
VALUES (%(nome)s)
RETURNING id, nome
