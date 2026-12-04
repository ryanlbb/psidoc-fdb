-- Dados iniciais do TP2 (PsiDoc), preservando todos os registros e ids conhecidos
-- com OVERRIDING SYSTEM VALUE e ajuste posterior das sequências IDENTITY via setval.

INSERT INTO usuario (id, nome, email, cpf, telefone, senha, esta_ativo, criado_em)
OVERRIDING SYSTEM VALUE
VALUES (1, 'Helena Cavalcante Lima', 'helena.lima@psidoc.com.br', '15881399803',
        '(88) 98861-9975', 'senha123', TRUE, '2026-01-06 09:00:00-03'),
       (2, 'Rodrigo Albuquerque Neto', 'rodrigo.neto@psidoc.com.br', '79730911495',
        '(88) 99672-2606', 'senha123', TRUE, '2026-01-07 09:00:00-03'),
       (3, 'Mariana Freitas Bezerra', 'mariana.bezerra@psidoc.com.br', '70753645530',
        '(88) 99648-7166', 'senha123', TRUE, '2026-01-08 09:00:00-03'),
       (4, 'Eduardo Siqueira Prado', 'eduardo.prado@psidoc.com.br', '81518844790',
        '(88) 98288-6062', 'senha123', TRUE, '2026-01-09 09:00:00-03'),
       (5, 'Larissa Monteiro Alencar', 'larissa.alencar@psidoc.com.br', '05576169808',
        '(88) 99020-2907', 'senha123', TRUE, '2026-01-10 09:00:00-03'),
       (6, 'Thiago Menezes Furtado', 'thiago.furtado@psidoc.com.br', '68976846940',
        '(88) 99896-8851', 'senha123', TRUE, '2026-02-11 09:00:00-03'),
       (7, 'Beatriz Holanda Sampaio', 'beatriz.sampaio@psidoc.com.br', '88093208160',
        '(88) 99469-8035', 'senha123', TRUE, '2026-02-12 09:00:00-03'),
       (8, 'Gustavo Pinheiro Cunha', 'gustavo.cunha@psidoc.com.br', '72731778490',
        '(88) 99146-7587', 'senha123', TRUE, '2026-02-13 09:00:00-03'),
       (9, 'Renata Vasconcelos Dias', 'renata.dias@psidoc.com.br', '48876634479',
        '(88) 98018-1542', 'senha123', TRUE, '2026-02-14 09:00:00-03'),
       (10, 'Felipe Aragão Teles', 'felipe.teles@psidoc.com.br', '29787534712',
        '(88) 98955-9376', 'senha123', TRUE, '2026-02-15 09:00:00-03'),
       (11, 'Cristina Bezerra Maia', 'cristina.maia@psidoc.com.br', '76804571746',
        '(88) 99411-9440', 'senha123', TRUE, '2026-02-16 09:00:00-03'),
       (12, 'Marcelo Rocha Queiroz', 'marcelo.queiroz@psidoc.com.br', '47267147593',
        '(88) 98197-4188', 'senha123', TRUE, '2026-03-17 09:00:00-03'),
       (13, 'Aline Torres Benevides', 'aline.benevides@psidoc.com.br', '62701079896',
        '(88) 99909-2360', 'senha123', TRUE, '2026-03-18 09:00:00-03'),
       (14, 'Ricardo Sá Fontenele', 'ricardo.fontenele@psidoc.com.br', '93319084585',
        '(88) 98316-1084', 'senha123', FALSE, '2026-03-19 09:00:00-03'),
       (15, 'Vanessa Lobo Girão', 'vanessa.girao@psidoc.com.br', '59972837980',
        '(88) 98268-9269', 'senha123', TRUE, '2026-03-20 09:00:00-03');

INSERT INTO psicologo (usuario_id, numero_crp)
VALUES (1, 'CRP 11/10234'),
       (2, 'CRP 11/10587'),
       (3, 'CRP 11/11042'),
       (4, 'CRP 11/11376'),
       (5, 'CRP 11/11809'),
       (6, 'CRP 11/12150'),
       (7, 'CRP 11/12493'),
       (8, 'CRP 11/12877'),
       (9, 'CRP 11/13205'),
       (10, 'CRP 11/13641');

INSERT INTO gestor (usuario_id)
VALUES (6), (7), (8), (9), (10), (11), (12), (13), (14), (15);

INSERT INTO especialidade (id, nome)
OVERRIDING SYSTEM VALUE
VALUES (1, 'Psicologia Clínica'),
       (2, 'Neuropsicologia'),
       (3, 'Psicologia Infantil'),
       (4, 'Psicologia Escolar'),
       (5, 'Terapia Cognitivo-Comportamental'),
       (6, 'Psicologia Organizacional'),
       (7, 'Psicologia Hospitalar'),
       (8, 'Terapia de Casal e Família'),
       (9, 'Psicologia do Esporte'),
       (10, 'Psicologia Social');

INSERT INTO vinculo_especialidade_psicologo (id, especialidade_id, psicologo_id)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 1),
       (2, 5, 1),
       (3, 2, 2),
       (4, 3, 3),
       (5, 4, 3),
       (6, 1, 4),
       (7, 5, 5),
       (8, 8, 6),
       (9, 1, 7),
       (10, 3, 8),
       (11, 7, 9),
       (12, 9, 10),
       (13, 2, 4),
       (14, 8, 7);

INSERT INTO disponibilidade_agenda (id, psicologo_id, dia_semana, janela_hora_inicio, janela_hora_fim)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'SEGUNDA', '08:00', '12:00'),
       (2, 1, 'QUARTA', '14:00', '18:00'),
       (3, 2, 'TERCA', '08:00', '12:00'),
       (4, 2, 'QUINTA', '14:00', '18:00'),
       (5, 3, 'SEGUNDA', '14:00', '18:00'),
       (6, 3, 'SEXTA', '08:00', '12:00'),
       (7, 4, 'TERCA', '14:00', '18:00'),
       (8, 4, 'QUINTA', '08:00', '12:00'),
       (9, 5, 'QUARTA', '08:00', '12:00'),
       (10, 5, 'SEXTA', '14:00', '18:00'),
       (11, 6, 'SEGUNDA', '08:00', '12:00'),
       (12, 6, 'SABADO', '08:00', '12:00'),
       (13, 7, 'TERCA', '08:00', '12:00'),
       (14, 7, 'QUINTA', '14:00', '18:00'),
       (15, 8, 'QUARTA', '14:00', '18:00'),
       (16, 8, 'SEXTA', '08:00', '12:00'),
       (17, 9, 'SEGUNDA', '14:00', '18:00'),
       (18, 9, 'QUINTA', '08:00', '12:00'),
       (19, 10, 'TERCA', '14:00', '18:00'),
       (20, 10, 'SABADO', '08:00', '12:00');

INSERT INTO endereco (id, logradouro, numero, complemento, bairro, municipio, estado, cep)
OVERRIDING SYSTEM VALUE
VALUES (1, 'Rua Coronel Antônio Joca', '120', NULL, 'Centro', 'Quixadá', 'CE', '63900000'),
       (2, 'Av. Plácido Castelo', '845', 'Apto 201', 'Planalto Universitário', 'Quixadá', 'CE', '63902580'),
       (3, 'Rua José de Queiroz', '33', NULL, 'Campo Velho', 'Quixadá', 'CE', '63900120'),
       (4, 'Rua Padre Pedro de Alencar', '410', 'Casa B', 'Combate', 'Quixadá', 'CE', '63900250'),
       (5, 'Av. Dom José', '1500', NULL, 'Centro', 'Quixeramobim', 'CE', '63800000'),
       (6, 'Rua Vereador Mário Tavares', '77', NULL, 'Alto São Francisco', 'Quixadá', 'CE', '63902210'),
       (7, 'Rua Santos Dumont', '256', 'Sala 3', 'Aldeota', 'Fortaleza', 'CE', '60150160'),
       (8, 'Rua Sete de Setembro', '98', NULL, 'Centro', 'Banabuiú', 'CE', '63960000'),
       (9, 'Rua Francisco Mendes', '512', NULL, 'Jardim Oasis', 'Quixadá', 'CE', '63902050'),
       (10, 'Av. Pedro II', '990', 'Bloco C', 'Benfica', 'Fortaleza', 'CE', '60015151'),
       (11, 'Rua Tenente Lisboa', '64', NULL, 'Centro', 'Senador Pompeu', 'CE', '63600000'),
       (12, 'Rua da Paz', 'S/N', NULL, 'Cohab', 'Quixadá', 'CE', '63900400'),
       (13, 'Rua Cel. Linhares', '305', NULL, 'Centro', 'Russas', 'CE', '62900000'),
       (14, 'Av. Santos Dumont', '2210', 'Apto 804', 'Papicu', 'Fortaleza', 'CE', '60150161');

INSERT INTO paciente (id, endereco_id, nome, data_nascimento, telefone, cpf, esta_ativo, genero)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'Lucas Almeida Rocha', '2015-03-12', '(88) 98595-2383', '62294866282', TRUE, 'MASCULINO'),
       (2, 2, 'Maria Eduarda Lima', '2012-07-25', '(88) 99065-4222', '60161055036', TRUE, 'FEMININO'),
       (3, 3, 'João Pedro Santos', '2010-11-02', '(88) 98052-9362', '75475177902', TRUE, 'MASCULINO'),
       (4, 4, 'Ana Beatriz Costa', '1994-05-18', '(88) 99266-3797', '29836957944', TRUE, 'FEMININO'),
       (5, 5, 'Carlos Henrique Oliveira', '1987-09-30', '(88) 98477-2138', '86032080773', TRUE, 'MASCULINO'),
       (6, 6, 'Fernanda Ribeiro Gomes', '1991-01-14', '(88) 99777-4088', '70283822228', TRUE, 'FEMININO'),
       (7, 7, 'Rafael Souza Barros', '2001-06-21', '(88) 98798-5469', '68616425250', TRUE, 'MASCULINO'),
       (8, 8, 'Juliana Martins Pires', '1979-12-08', '(88) 98539-8600', '76472587701', TRUE, 'FEMININO'),
       (9, 9, 'Pedro Henrique Nogueira', '2016-08-03', '(88) 98245-9638', '84133017501', TRUE, 'MASCULINO'),
       (10, 10, 'Camila Ferreira Duarte', '1998-04-27', '(88) 98835-9930', '20525898301', FALSE, 'FEMININO'),
       (11, 11, 'Gabriel Teixeira Moura', '2009-02-19', '(88) 98224-5595', '89394948228', TRUE, 'MASCULINO'),
       (12, 12, 'Sofia Carvalho Andrade', '2014-10-10', '(88) 98207-5320', '16210521843', TRUE, 'FEMININO'),
       (13, 13, 'Marcos Vinícius Pereira', '1983-03-05', '(88) 98642-5534', '91452441030', TRUE, 'MASCULINO'),
       (14, 14, 'Alex Moreira Lacerda', '1996-07-16', '(88) 98843-5211', '60013041142', TRUE, 'OUTRO');

INSERT INTO prontuario (id, paciente_id, status, renda_familiar, observacoes)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'EM_ATENDIMENTO', 7500.00,
        'Dificuldade de adaptação escolar e irritabilidade; família engajada no processo.'),
       (2, 2, 'EM_ATENDIMENTO', 3200.00,
        'Queixa de ansiedade em contexto de avaliações; acompanhamento com apoio da escola.'),
       (3, 3, 'EM_ATENDIMENTO', 4100.00,
        'Isolamento social e queda de rendimento; trabalho de habilidades sociais.'),
       (4, 4, 'EM_ATENDIMENTO', 2800.00,
        'Sintomas de ansiedade relacionados ao trabalho; boa adesão à terapia.'),
       (5, 5, 'EM_ATENDIMENTO', 5600.00,
        'Dificuldades de sono e estresse ocupacional; técnicas de relaxamento em curso.'),
       (6, 6, 'EM_ATENDIMENTO', 3900.00,
        'Luto recente; suporte emocional e reconstrução de rotina.'),
       (7, 7, 'EM_ATENDIMENTO', 2100.00,
        'Avaliação neuropsicológica por queixas de atenção e memória.'),
       (8, 8, 'EM_ATENDIMENTO', 6200.00,
        'Processo concluído com alta terapêutica; metas de tratamento atingidas.'),
       (9, 9, 'EM_ATENDIMENTO', 8800.00,
        'Agitação e dificuldade de concentração em sala; orientação aos pais.'),
       (10, 10, 'EM_ATENDIMENTO', 3000.00,
        'Atendimento interrompido por mudança de cidade; encaminhamento realizado.'),
       (11, 11, 'EM_ATENDIMENTO', 9500.00,
        'Ansiedade de desempenho esportivo; acompanhamento quinzenal.'),
       (12, 12, 'EM_ATENDIMENTO', 4700.00,
        'Medos noturnos e dificuldade de separação; ludoterapia semanal.');

INSERT INTO responsavel_legal (id, endereco_id, nome, data_nascimento, telefone, cpf, email)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'Roberto Almeida Rocha', '1985-02-10', '(88) 99404-6739', '57990659301', 'roberto.rocha@email.com'),
       (2, 1, 'Patrícia Almeida Rocha', '1987-06-22', '(88) 99216-8580', '61584645032', 'patricia.rocha@email.com'),
       (3, 2, 'Cláudia Lima Sousa', '1983-09-14', '(88) 99506-8155', '04541465906', 'claudia.sousa@email.com'),
       (4, 3, 'Antônio Santos Filho', '1980-01-30', '(88) 99849-1332', '85380129161', 'antonio.santos@email.com'),
       (5, 9, 'Luciana Nogueira Alves', '1989-11-05', '(88) 98242-1611', '28594069219', 'luciana.alves@email.com'),
       (6, 9, 'Sérgio Nogueira Alves', '1986-04-17', '(88) 98729-7804', '66363228026', 'sergio.alves@email.com'),
       (7, 11, 'Helena Moura Cardoso', '1981-08-09', '(88) 99354-9869', '86423004854', 'helena.cardoso@email.com'),
       (8, 11, 'Paulo Moura Cardoso', '1979-12-25', '(88) 98980-7846', '45291280832', 'paulo.cardoso@email.com'),
       (9, 12, 'Beatriz Carvalho Andrade', '1988-03-03', '(88) 99679-5345', '58500370394', 'beatriz.andrade@email.com'),
       (10, 12, 'Ivone Carvalho Andrade', '1955-10-20', '(88) 99390-9333', '26538453503', 'ivone.andrade@email.com'),
       (11, 3, 'Tiago Santos Neto', '2002-05-12', '(88) 98735-8524', '78794326207', 'tiago.neto@email.com');

INSERT INTO vinculo_paciente_responsavel (paciente_id, responsavel_id, parentesco)
VALUES (1, 1, 'PAI'),
       (1, 2, 'MAE'),
       (2, 3, 'MAE'),
       (3, 4, 'PAI'),
       (3, 11, 'IRMAO'),
       (9, 5, 'MAE'),
       (9, 6, 'PAI'),
       (11, 7, 'MAE'),
       (11, 8, 'PAI'),
       (12, 9, 'MAE'),
       (12, 10, 'OUTRO');

INSERT INTO vinculo_psicologo_paciente (id, psicologo_id, paciente_id, data_inicio)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 4, '2026-01-12'),
       (2, 1, 5, '2026-02-02'),
       (3, 2, 7, '2026-03-09'),
       (4, 3, 1, '2026-02-16'),
       (5, 3, 2, '2026-02-23'),
       (6, 3, 9, '2026-04-06'),
       (7, 4, 6, '2026-01-26'),
       (8, 4, 3, '2026-03-02'),
       (9, 5, 8, '2026-01-19'),
       (10, 6, 13, '2026-05-04'),
       (11, 7, 10, '2026-02-09'),
       (12, 8, 12, '2026-05-18'),
       (13, 9, 14, '2026-06-01'),
       (14, 10, 11, '2026-06-15');

INSERT INTO agendamento (
    id, paciente_id, disponibilidade_id, vinculo_especialidade_id,
    valor_cobrado, data_agendamento, hora_inicio, hora_fim, status_agendamento, cancelado_em
)
OVERRIDING SYSTEM VALUE
VALUES (1, 4, 1, 1, 180.00, '2026-10-05', '08:00', '08:50', 'CONCLUIDO', NULL),
       (2, 5, 1, 1, 180.00, '2026-10-05', '09:00', '09:50', 'CONCLUIDO', NULL),
       (3, 4, 2, 2, 200.00, '2026-10-07', '14:00', '14:50', 'CONCLUIDO', NULL),
       (4, 7, 3, 3, 250.00, '2026-10-06', '08:00', '08:50', 'CONCLUIDO', NULL),
       (5, 1, 5, 4, 160.00, '2026-10-05', '14:00', '14:50', 'CONCLUIDO', NULL),
       (6, 2, 5, 5, 150.00, '2026-10-05', '15:00', '15:50', 'CONCLUIDO', NULL),
       (7, 9, 6, 4, 160.00, '2026-10-09', '08:00', '08:50', 'CONCLUIDO', NULL),
       (8, 6, 7, 6, 170.00, '2026-10-06', '14:00', '14:50', 'CONCLUIDO', NULL),
       (9, 3, 8, 6, 170.00, '2026-10-08', '08:00', '08:50', 'CONCLUIDO', NULL),
       (10, 8, 9, 7, 190.00, '2026-08-19', '08:00', '08:50', 'CONCLUIDO', NULL),
       (11, 13, 11, 8, 220.00, '2026-10-12', '08:00', '08:50', 'CONCLUIDO', NULL),
       (12, 10, 13, 9, 180.00, '2026-07-07', '08:00', '08:50', 'CONCLUIDO', NULL),
       (13, 12, 16, 10, 160.00, '2026-10-16', '08:00', '08:50', 'CONCLUIDO', NULL),
       (14, 14, 17, 11, 200.00, '2026-10-19', '14:00', '14:50', 'CONCLUIDO', NULL),
       (15, 11, 19, 12, 210.00, '2026-10-20', '14:00', '14:50', 'CONCLUIDO', NULL),
       (16, 11, 20, 12, 210.00, '2026-10-24', '08:00', '08:50', 'CONCLUIDO', NULL),
       (17, 1, 5, 4, 160.00, '2026-10-12', '14:00', '14:50', 'CONCLUIDO', NULL),
       (18, 7, 4, 3, 250.00, '2026-10-22', '14:00', '14:50', 'CONCLUIDO', NULL),
       (19, 6, 8, 13, 240.00, '2026-10-29', '08:00', '08:50', 'CONCLUIDO', NULL),
       (20, 13, 12, 8, 220.00, '2026-10-31', '08:00', '08:50', 'CONCLUIDO', NULL),
       (21, 4, 1, 1, 180.00, '2026-11-02', '08:00', '08:50', 'CONCLUIDO', NULL),
       (22, 5, 1, 1, 180.00, '2026-11-02', '09:00', '09:50', 'CONCLUIDO', NULL),
       (23, 4, 1, 1, 180.00, '2026-10-12', '08:00', '08:50', 'CANCELADO', '2026-10-10 15:30:00-03'),
       (24, 9, 5, 4, 160.00, '2026-10-19', '14:00', '14:50', 'CANCELADO', '2026-10-18 09:00:00-03'),
       (25, 12, 15, 10, 160.00, '2026-10-21', '14:00', '14:50', 'CANCELADO', '2026-10-20 18:00:00-03'),
       (26, 4, 1, 1, 180.00, '2026-11-09', '08:00', '08:50', 'AGENDADO', NULL),
       (27, 5, 2, 1, 180.00, '2026-11-11', '14:00', '14:50', 'AGENDADO', NULL),
       (28, 7, 3, 3, 250.00, '2026-11-10', '08:00', '08:50', 'AGENDADO', NULL),
       (29, 1, 6, 4, 160.00, '2026-11-13', '08:00', '08:50', 'AGENDADO', NULL),
       (30, 12, 16, 10, 160.00, '2026-11-13', '09:00', '09:50', 'AGENDADO', NULL),
       (31, 14, 18, 11, 200.00, '2026-11-12', '08:00', '08:50', 'AGENDADO', NULL),
       (32, 13, 11, 8, 220.00, '2026-11-09', '08:00', '08:50', 'AGENDADO', NULL);

INSERT INTO pagamento (
    id, agendamento_id, forma_pagamento, status_pagamento, quantidade_parcelas, data_pagamento
)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'CREDITO', 'PENDENTE', 2, NULL),
       (2, 2, 'DEBITO', 'PENDENTE', 1, NULL),
       (3, 3, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (4, 4, 'PIX', 'PENDENTE', 1, NULL),
       (5, 5, 'CREDITO', 'PENDENTE', 3, NULL),
       (6, 6, 'DEBITO', 'PENDENTE', 1, NULL),
       (7, 7, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (8, 8, 'PIX', 'PENDENTE', 1, NULL),
       (9, 9, 'CREDITO', 'PENDENTE', 1, NULL),
       (10, 10, 'DEBITO', 'PENDENTE', 1, NULL),
       (11, 11, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (12, 12, 'PIX', 'PENDENTE', 1, NULL),
       (13, 13, 'CREDITO', 'PENDENTE', 2, NULL),
       (14, 14, 'DEBITO', 'PENDENTE', 1, NULL),
       (15, 16, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (16, 17, 'PIX', 'PENDENTE', 1, NULL),
       (17, 18, 'CREDITO', 'PENDENTE', 3, NULL),
       (18, 19, 'DEBITO', 'PENDENTE', 1, NULL),
       (19, 21, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (20, 22, 'PIX', 'PENDENTE', 1, NULL),
       (21, 26, 'CREDITO', 'PENDENTE', 1, NULL),
       (22, 27, 'DEBITO', 'PENDENTE', 1, NULL),
       (23, 28, 'DINHEIRO', 'PENDENTE', 1, NULL),
       (24, 29, 'PIX', 'PENDENTE', 1, NULL),
       (25, 30, 'CREDITO', 'PENDENTE', 2, NULL),
       (26, 31, 'DEBITO', 'PENDENTE', 1, NULL),
       (27, 32, 'DINHEIRO', 'PENDENTE', 1, NULL);

INSERT INTO sessao_atendimento (
    id, agendamento_id, inicio_real, fim_real, status_presenca, justificativa_falta
)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, '2026-10-05 08:05:00-03', '2026-10-05 08:55:00-03', 'PRESENTE', NULL),
       (2, 2, '2026-10-05 09:00:00-03', '2026-10-05 09:50:00-03', 'PRESENTE', NULL),
       (3, 3, '2026-10-07 14:04:00-03', '2026-10-07 14:54:00-03', 'PRESENTE', NULL),
       (4, 4, '2026-10-06 08:05:00-03', '2026-10-06 08:55:00-03', 'PRESENTE', NULL),
       (5, 5, '2026-10-05 14:00:00-03', '2026-10-05 14:50:00-03', 'PRESENTE', NULL),
       (6, 6, '2026-10-05 15:02:00-03', '2026-10-05 15:52:00-03', 'PRESENTE', NULL),
       (7, 7, '2026-10-09 08:00:00-03', '2026-10-09 08:50:00-03', 'PRESENTE', NULL),
       (8, 8, '2026-10-06 14:04:00-03', '2026-10-06 14:54:00-03', 'PRESENTE', NULL),
       (9, 9, NULL, NULL, 'AUSENTE', 'Prova escolar no mesmo horário'),
       (10, 10, '2026-08-19 08:04:00-03', '2026-08-19 08:54:00-03', 'PRESENTE', NULL),
       (11, 11, '2026-10-12 08:04:00-03', '2026-10-12 08:54:00-03', 'PRESENTE', NULL),
       (12, 12, '2026-07-07 08:02:00-03', '2026-07-07 08:52:00-03', 'PRESENTE', NULL),
       (13, 13, '2026-10-16 08:00:00-03', '2026-10-16 08:50:00-03', 'PRESENTE', NULL),
       (14, 14, '2026-10-19 14:00:00-03', '2026-10-19 14:50:00-03', 'PRESENTE', NULL),
       (15, 15, NULL, NULL, 'AUSENTE', 'Treino fora da cidade'),
       (16, 16, '2026-10-24 08:02:00-03', '2026-10-24 08:52:00-03', 'PRESENTE', NULL),
       (17, 17, '2026-10-12 14:04:00-03', '2026-10-12 14:54:00-03', 'PRESENTE', NULL),
       (18, 18, '2026-10-22 14:00:00-03', '2026-10-22 14:50:00-03', 'PRESENTE', NULL),
       (19, 19, '2026-10-29 08:05:00-03', '2026-10-29 08:55:00-03', 'PRESENTE', NULL),
       (20, 20, NULL, NULL, 'AUSENTE', 'Imprevisto familiar'),
       (21, 21, '2026-11-02 08:05:00-03', '2026-11-02 08:55:00-03', 'PRESENTE', NULL),
       (22, 22, '2026-11-02 09:02:00-03', '2026-11-02 09:52:00-03', 'PRESENTE', NULL);

INSERT INTO evolucao_psicologica (id, sessao_id, texto_evolucao)
OVERRIDING SYSTEM VALUE
VALUES (1, 1, 'Paciente relatou melhora na qualidade do sono. Trabalhadas técnicas de respiração diafragmática e registro de pensamentos.'),
       (2, 2, 'Sessão focada em manejo da ansiedade antecipatória no trabalho. Paciente aderiu às tarefas de casa.'),
       (3, 3, 'Aplicada reestruturação cognitiva sobre crenças de autocobrança. Boa participação.'),
       (4, 4, 'Realizada bateria de testes de atenção sustentada. Resultados preliminares abaixo da média esperada.'),
       (5, 5, 'Ludoterapia: criança expressou medo de separação por meio de desenho. Vínculo terapêutico em consolidação.'),
       (6, 6, 'Trabalhada comunicação assertiva com colegas. Relato de menor irritabilidade na semana.'),
       (7, 7, 'Atividade lúdica com foco em regulação emocional. Pais orientados quanto à rotina de sono.'),
       (8, 8, 'Discutido luto e reorganização da rotina. Paciente emocionada, porém colaborativa.'),
       (9, 10, 'Encerramento do processo: revisão das metas e plano de prevenção de recaídas. Alta terapêutica.'),
       (10, 11, 'Sessão de terapia de casal: exercício de escuta ativa e combinados semanais.'),
       (11, 12, 'Revisão do histórico e metas; paciente relatou maior engajamento nas atividades diárias.'),
       (12, 13, 'Brincadeira dirigida sobre medos noturnos; criança relatou dormir melhor.'),
       (13, 14, 'Acolhimento e escuta; exploradas estratégias de enfrentamento em contexto hospitalar.'),
       (14, 16, 'Treino de visualização e controle de respiração para situações de competição.'),
       (15, 17, 'Segunda sessão da série: tarefas de exposição gradual revisadas com sucesso.'),
       (16, 18, 'Reavaliação cognitiva parcial: desempenho em memória operacional dentro do esperado.'),
       (17, 19, 'Sessão de seguimento: manutenção dos ganhos e ajuste das metas do próximo mês.');

UPDATE pagamento AS pg
   SET status_pagamento = 'PAGO',
       data_pagamento   = (a.data_agendamento + TIME '18:30') AT TIME ZONE 'America/Fortaleza'
  FROM agendamento AS a
 WHERE a.id = pg.agendamento_id
   AND pg.id IN (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 17);

UPDATE pagamento
   SET status_pagamento = 'ATRASADO'
 WHERE status_pagamento = 'PENDENTE'
   AND agendamento_id IN (
       SELECT id FROM agendamento WHERE data_agendamento < DATE '2026-10-20'
   );

UPDATE vinculo_psicologo_paciente
   SET data_fim            = DATE '2026-08-31',
       motivo_encerramento = 'Alta terapêutica'
 WHERE id = 9;

UPDATE vinculo_psicologo_paciente
   SET data_fim            = DATE '2026-07-15',
       motivo_encerramento = 'Mudança de cidade do paciente'
 WHERE id = 11;

UPDATE prontuario
   SET status = 'ENCERRADO'
 WHERE paciente_id IN (8, 10);

UPDATE paciente
   SET telefone = '(88) 99999-0014'
 WHERE id = 14;

-- Ajusta todas as sequências IDENTITY após a carga com ids explícitos
SELECT setval(pg_get_serial_sequence('usuario', 'id'), (SELECT MAX(id) FROM usuario));
SELECT setval(pg_get_serial_sequence('especialidade', 'id'), (SELECT MAX(id) FROM especialidade));
SELECT setval(pg_get_serial_sequence('vinculo_especialidade_psicologo', 'id'), (SELECT MAX(id) FROM vinculo_especialidade_psicologo));
SELECT setval(pg_get_serial_sequence('disponibilidade_agenda', 'id'), (SELECT MAX(id) FROM disponibilidade_agenda));
SELECT setval(pg_get_serial_sequence('endereco', 'id'), (SELECT MAX(id) FROM endereco));
SELECT setval(pg_get_serial_sequence('paciente', 'id'), (SELECT MAX(id) FROM paciente));
SELECT setval(pg_get_serial_sequence('prontuario', 'id'), (SELECT MAX(id) FROM prontuario));
SELECT setval(pg_get_serial_sequence('responsavel_legal', 'id'), (SELECT MAX(id) FROM responsavel_legal));
SELECT setval(pg_get_serial_sequence('vinculo_psicologo_paciente', 'id'), (SELECT MAX(id) FROM vinculo_psicologo_paciente));
SELECT setval(pg_get_serial_sequence('agendamento', 'id'), (SELECT MAX(id) FROM agendamento));
SELECT setval(pg_get_serial_sequence('pagamento', 'id'), (SELECT MAX(id) FROM pagamento));
SELECT setval(pg_get_serial_sequence('sessao_atendimento', 'id'), (SELECT MAX(id) FROM sessao_atendimento));
SELECT setval(pg_get_serial_sequence('evolucao_psicologica', 'id'), (SELECT MAX(id) FROM evolucao_psicologica));
