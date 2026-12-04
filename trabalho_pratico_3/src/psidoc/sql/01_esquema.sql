-- Esquema PsiDoc (adaptado do Trabalho Prático 2 para o TP3).
-- Chaves substitutas BIGINT GENERATED ALWAYS AS IDENTITY nas entidades principais,
-- mantendo as chaves naturais como UNIQUE e todas as restrições explicitamente nomeadas.

-- Tipos enumerados do domínio clínico e administrativo
CREATE TYPE genero AS ENUM ('FEMININO', 'MASCULINO', 'OUTRO');
CREATE TYPE parentesco AS ENUM ('PAI', 'MAE', 'IRMAO', 'IRMA', 'OUTRO');
CREATE TYPE status_agendamento AS ENUM ('AGENDADO', 'CANCELADO', 'CONCLUIDO');
CREATE TYPE status_prontuario AS ENUM ('EM_ATENDIMENTO', 'ENCERRADO');
CREATE TYPE status_pagamento AS ENUM ('PENDENTE', 'PAGO', 'ATRASADO');
CREATE TYPE forma_pagamento AS ENUM ('PIX', 'CREDITO', 'DEBITO', 'DINHEIRO');
CREATE TYPE status_presenca AS ENUM ('PRESENTE', 'AUSENTE');
CREATE TYPE dia_semana AS ENUM (
    'SEGUNDA', 'TERCA', 'QUARTA', 'QUINTA', 'SEXTA', 'SABADO', 'DOMINGO'
);

-- Endereços compartilháveis entre pacientes e responsáveis da mesma família
CREATE TABLE endereco (
    id          BIGINT GENERATED ALWAYS AS IDENTITY,
    logradouro  VARCHAR(120) NOT NULL,
    numero      VARCHAR(10)  NOT NULL,
    complemento VARCHAR(60),
    bairro      VARCHAR(80)  NOT NULL,
    municipio   VARCHAR(80)  NOT NULL,
    estado      CHAR(2)      NOT NULL,
    cep         CHAR(8)      NOT NULL,
    CONSTRAINT pk_endereco PRIMARY KEY (id),
    CONSTRAINT ck_endereco_uf CHECK (estado ~ '^[A-Z]{2}$'),
    CONSTRAINT ck_endereco_cep CHECK (cep ~ '^[0-9]{8}$')
);

-- Pacientes atendidos pela clínica (chave natural: cpf)
CREATE TABLE paciente (
    id              BIGINT GENERATED ALWAYS AS IDENTITY,
    endereco_id     BIGINT       NOT NULL,
    nome            VARCHAR(120) NOT NULL,
    data_nascimento DATE         NOT NULL,
    telefone        VARCHAR(20),
    cpf             CHAR(11)     NOT NULL,
    esta_ativo      BOOLEAN      NOT NULL DEFAULT TRUE,
    genero          genero       NOT NULL,
    CONSTRAINT pk_paciente PRIMARY KEY (id),
    CONSTRAINT uq_paciente_cpf UNIQUE (cpf),
    CONSTRAINT ck_paciente_cpf CHECK (cpf ~ '^[0-9]{11}$'),
    CONSTRAINT ck_paciente_nascimento CHECK (data_nascimento >= DATE '1900-01-01'),
    CONSTRAINT fk_paciente_endereco FOREIGN KEY (endereco_id)
        REFERENCES endereco (id) ON DELETE RESTRICT
);

-- Prontuário clínico (relação 1:1 com paciente)
CREATE TABLE prontuario (
    id             BIGINT GENERATED ALWAYS AS IDENTITY,
    paciente_id    BIGINT            NOT NULL,
    status         status_prontuario NOT NULL DEFAULT 'EM_ATENDIMENTO',
    renda_familiar NUMERIC(10, 2),
    observacoes    TEXT,
    CONSTRAINT pk_prontuario PRIMARY KEY (id),
    CONSTRAINT uq_prontuario_paciente UNIQUE (paciente_id),
    CONSTRAINT ck_prontuario_renda CHECK (renda_familiar IS NULL OR renda_familiar >= 0),
    CONSTRAINT fk_prontuario_paciente FOREIGN KEY (paciente_id)
        REFERENCES paciente (id) ON DELETE RESTRICT
);

-- Responsáveis legais de pacientes menores de idade
CREATE TABLE responsavel_legal (
    id              BIGINT GENERATED ALWAYS AS IDENTITY,
    endereco_id     BIGINT       NOT NULL,
    nome            VARCHAR(120) NOT NULL,
    data_nascimento DATE         NOT NULL,
    telefone        VARCHAR(20),
    cpf             CHAR(11)     NOT NULL,
    email           VARCHAR(254),
    CONSTRAINT pk_responsavel_legal PRIMARY KEY (id),
    CONSTRAINT uq_responsavel_cpf UNIQUE (cpf),
    CONSTRAINT ck_responsavel_cpf CHECK (cpf ~ '^[0-9]{11}$'),
    CONSTRAINT fk_responsavel_endereco FOREIGN KEY (endereco_id)
        REFERENCES endereco (id) ON DELETE RESTRICT
);

-- Associação N:M entre paciente e responsável legal (chave composta)
CREATE TABLE vinculo_paciente_responsavel (
    paciente_id    BIGINT     NOT NULL,
    responsavel_id BIGINT     NOT NULL,
    parentesco     parentesco NOT NULL,
    CONSTRAINT pk_vinculo_paciente_responsavel PRIMARY KEY (paciente_id, responsavel_id),
    CONSTRAINT fk_vpr_paciente FOREIGN KEY (paciente_id)
        REFERENCES paciente (id) ON DELETE RESTRICT,
    CONSTRAINT fk_vpr_responsavel FOREIGN KEY (responsavel_id)
        REFERENCES responsavel_legal (id) ON DELETE RESTRICT
);

-- Usuários do sistema (especializados em psicologo e/ou gestor)
CREATE TABLE usuario (
    id            BIGINT GENERATED ALWAYS AS IDENTITY,
    nome          VARCHAR(120) NOT NULL,
    email         VARCHAR(254) NOT NULL,
    cpf           CHAR(11)     NOT NULL,
    telefone      VARCHAR(20),
    senha         VARCHAR(100) NOT NULL,
    esta_ativo    BOOLEAN      NOT NULL DEFAULT TRUE,
    criado_em     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    atualizado_em TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    CONSTRAINT pk_usuario PRIMARY KEY (id),
    CONSTRAINT uq_usuario_cpf UNIQUE (cpf),
    CONSTRAINT ck_usuario_cpf CHECK (cpf ~ '^[0-9]{11}$'),
    CONSTRAINT ck_usuario_email CHECK (
        email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
    )
);

CREATE UNIQUE INDEX uq_usuario_email ON usuario (lower(email));

-- Psicólogos (especialização 1:1 de usuario)
CREATE TABLE psicologo (
    usuario_id BIGINT      NOT NULL,
    numero_crp VARCHAR(20) NOT NULL,
    CONSTRAINT pk_psicologo PRIMARY KEY (usuario_id),
    CONSTRAINT uq_psicologo_crp UNIQUE (numero_crp),
    CONSTRAINT fk_psicologo_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuario (id) ON DELETE RESTRICT
);

-- Gestores da clínica (especialização 1:1 de usuario)
CREATE TABLE gestor (
    usuario_id BIGINT NOT NULL,
    CONSTRAINT pk_gestor PRIMARY KEY (usuario_id),
    CONSTRAINT fk_gestor_usuario FOREIGN KEY (usuario_id)
        REFERENCES usuario (id) ON DELETE RESTRICT
);

-- Catálogo de especialidades clínicas (chave natural: nome)
CREATE TABLE especialidade (
    id   BIGINT GENERATED ALWAYS AS IDENTITY,
    nome VARCHAR(80) NOT NULL,
    CONSTRAINT pk_especialidade PRIMARY KEY (id),
    CONSTRAINT uq_especialidade_nome UNIQUE (nome)
);

-- Vínculo N:M entre psicólogo e especialidade
CREATE TABLE vinculo_especialidade_psicologo (
    id               BIGINT GENERATED ALWAYS AS IDENTITY,
    especialidade_id BIGINT NOT NULL,
    psicologo_id     BIGINT NOT NULL,
    CONSTRAINT pk_vinculo_especialidade_psicologo PRIMARY KEY (id),
    CONSTRAINT uq_vinculo_especialidade_psicologo UNIQUE (especialidade_id, psicologo_id),
    CONSTRAINT fk_vep_especialidade FOREIGN KEY (especialidade_id)
        REFERENCES especialidade (id) ON DELETE RESTRICT,
    CONSTRAINT fk_vep_psicologo FOREIGN KEY (psicologo_id)
        REFERENCES psicologo (usuario_id) ON DELETE RESTRICT
);

-- Janelas semanais de disponibilidade dos psicólogos
CREATE TABLE disponibilidade_agenda (
    id                 BIGINT GENERATED ALWAYS AS IDENTITY,
    psicologo_id       BIGINT     NOT NULL,
    dia_semana         dia_semana NOT NULL,
    janela_hora_inicio TIME       NOT NULL,
    janela_hora_fim    TIME       NOT NULL,
    CONSTRAINT pk_disponibilidade_agenda PRIMARY KEY (id),
    CONSTRAINT uq_disponibilidade_janela UNIQUE (psicologo_id, dia_semana, janela_hora_inicio),
    CONSTRAINT ck_disponibilidade_janela CHECK (janela_hora_fim > janela_hora_inicio),
    CONSTRAINT fk_disponibilidade_psicologo FOREIGN KEY (psicologo_id)
        REFERENCES psicologo (usuario_id) ON DELETE RESTRICT
);

-- Vínculo terapêutico contínuo entre psicólogo e paciente
CREATE TABLE vinculo_psicologo_paciente (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY,
    psicologo_id        BIGINT NOT NULL,
    paciente_id         BIGINT NOT NULL,
    data_inicio         DATE   NOT NULL,
    data_fim            DATE,
    motivo_encerramento TEXT,
    CONSTRAINT pk_vinculo_psicologo_paciente PRIMARY KEY (id),
    CONSTRAINT uq_vpp_periodo UNIQUE (psicologo_id, paciente_id, data_inicio),
    CONSTRAINT ck_vpp_periodo CHECK (data_fim IS NULL OR data_fim >= data_inicio),
    CONSTRAINT ck_vpp_motivo CHECK (data_fim IS NOT NULL OR motivo_encerramento IS NULL),
    CONSTRAINT fk_vpp_psicologo FOREIGN KEY (psicologo_id)
        REFERENCES psicologo (usuario_id) ON DELETE RESTRICT,
    CONSTRAINT fk_vpp_paciente FOREIGN KEY (paciente_id)
        REFERENCES paciente (id) ON DELETE RESTRICT
);

-- Agendamentos de consulta
CREATE TABLE agendamento (
    id                       BIGINT GENERATED ALWAYS AS IDENTITY,
    paciente_id              BIGINT             NOT NULL,
    disponibilidade_id       BIGINT             NOT NULL,
    vinculo_especialidade_id BIGINT             NOT NULL,
    valor_cobrado            NUMERIC(10, 2)     NOT NULL,
    data_agendamento         DATE               NOT NULL,
    hora_inicio              TIME               NOT NULL,
    hora_fim                 TIME               NOT NULL,
    status_agendamento       status_agendamento NOT NULL DEFAULT 'AGENDADO',
    cancelado_em             TIMESTAMPTZ,
    CONSTRAINT pk_agendamento PRIMARY KEY (id),
    CONSTRAINT ck_agendamento_valor CHECK (valor_cobrado >= 0),
    CONSTRAINT ck_agendamento_horario CHECK (hora_fim > hora_inicio),
    CONSTRAINT ck_agendamento_cancelamento CHECK (
        (status_agendamento = 'CANCELADO') = (cancelado_em IS NOT NULL)
    ),
    CONSTRAINT fk_agendamento_paciente FOREIGN KEY (paciente_id)
        REFERENCES paciente (id) ON DELETE RESTRICT,
    CONSTRAINT fk_agendamento_disponibilidade FOREIGN KEY (disponibilidade_id)
        REFERENCES disponibilidade_agenda (id) ON DELETE RESTRICT,
    CONSTRAINT fk_agendamento_vinculo_especialidade FOREIGN KEY (vinculo_especialidade_id)
        REFERENCES vinculo_especialidade_psicologo (id) ON DELETE RESTRICT
);

-- Cobrança / pagamento associado ao agendamento (1:1)
CREATE TABLE pagamento (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY,
    agendamento_id      BIGINT           NOT NULL,
    forma_pagamento     forma_pagamento  NOT NULL,
    status_pagamento    status_pagamento NOT NULL DEFAULT 'PENDENTE',
    quantidade_parcelas INTEGER          NOT NULL DEFAULT 1,
    data_pagamento      TIMESTAMPTZ,
    CONSTRAINT pk_pagamento PRIMARY KEY (id),
    CONSTRAINT uq_pagamento_agendamento UNIQUE (agendamento_id),
    CONSTRAINT ck_pagamento_parcelas CHECK (quantidade_parcelas BETWEEN 1 AND 12),
    CONSTRAINT ck_pagamento_parcelas_forma CHECK (
        forma_pagamento = 'CREDITO' OR quantidade_parcelas = 1
    ),
    CONSTRAINT ck_pagamento_data CHECK (
        (status_pagamento = 'PAGO') = (data_pagamento IS NOT NULL)
    ),
    CONSTRAINT fk_pagamento_agendamento FOREIGN KEY (agendamento_id)
        REFERENCES agendamento (id) ON DELETE RESTRICT
);

-- Registro de presença/falta da sessão realizada (1:1 com agendamento)
CREATE TABLE sessao_atendimento (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY,
    agendamento_id      BIGINT          NOT NULL,
    inicio_real         TIMESTAMPTZ,
    fim_real            TIMESTAMPTZ,
    status_presenca     status_presenca NOT NULL,
    justificativa_falta VARCHAR(255),
    CONSTRAINT pk_sessao_atendimento PRIMARY KEY (id),
    CONSTRAINT uq_sessao_agendamento UNIQUE (agendamento_id),
    CONSTRAINT ck_sessao_periodo CHECK (
        fim_real IS NULL OR inicio_real IS NULL OR fim_real >= inicio_real
    ),
    CONSTRAINT ck_sessao_presente CHECK (
        status_presenca = 'AUSENTE' OR (inicio_real IS NOT NULL AND fim_real IS NOT NULL)
    ),
    CONSTRAINT ck_sessao_justificativa CHECK (
        status_presenca = 'AUSENTE' OR justificativa_falta IS NULL
    ),
    CONSTRAINT fk_sessao_agendamento FOREIGN KEY (agendamento_id)
        REFERENCES agendamento (id) ON DELETE RESTRICT
);

-- Evolução psicológica anotada pelo profissional após a sessão (1:1 com sessão)
CREATE TABLE evolucao_psicologica (
    id             BIGINT GENERATED ALWAYS AS IDENTITY,
    sessao_id      BIGINT NOT NULL,
    texto_evolucao TEXT   NOT NULL,
    CONSTRAINT pk_evolucao_psicologica PRIMARY KEY (id),
    CONSTRAINT uq_evolucao_sessao UNIQUE (sessao_id),
    CONSTRAINT ck_evolucao_texto CHECK (length(btrim(texto_evolucao)) > 0),
    CONSTRAINT fk_evolucao_sessao FOREIGN KEY (sessao_id)
        REFERENCES sessao_atendimento (id) ON DELETE RESTRICT
);

-- Índices para FKs, filtros e ordenações paginadas
CREATE INDEX idx_endereco_municipio_id ON endereco (municipio, logradouro, id);
CREATE INDEX idx_paciente_nome_id ON paciente (nome, id);
CREATE INDEX idx_paciente_endereco ON paciente (endereco_id);
CREATE INDEX idx_responsavel_endereco ON responsavel_legal (endereco_id);
CREATE INDEX idx_vpr_responsavel ON vinculo_paciente_responsavel (responsavel_id);
CREATE INDEX idx_vep_psicologo ON vinculo_especialidade_psicologo (psicologo_id);
CREATE INDEX idx_vpp_paciente ON vinculo_psicologo_paciente (paciente_id);
CREATE INDEX idx_agendamento_paciente ON agendamento (paciente_id, data_agendamento);
CREATE INDEX idx_agendamento_disponibilidade ON agendamento (disponibilidade_id);
CREATE INDEX idx_agendamento_vinculo ON agendamento (vinculo_especialidade_id);
CREATE INDEX idx_agendamento_data ON agendamento (data_agendamento, hora_inicio, id);

-- Índice parcial para cobranças em aberto
CREATE INDEX idx_pagamento_em_aberto ON pagamento (status_pagamento)
    WHERE status_pagamento <> 'PAGO';

-- Índice único parcial: impede dois vínculos terapêuticos abertos simultâneos
CREATE UNIQUE INDEX uq_vpp_vinculo_aberto
    ON vinculo_psicologo_paciente (psicologo_id, paciente_id)
    WHERE data_fim IS NULL;

-- Índice único parcial: impede conflito de horário na mesma janela (liberando cancelados)
CREATE UNIQUE INDEX uq_agendamento_sem_conflito
    ON agendamento (disponibilidade_id, data_agendamento, hora_inicio)
    WHERE status_agendamento <> 'CANCELADO';

-- Trigger 1: mantém atualizado_em em alterações de usuario
CREATE FUNCTION fn_usuario_atualizado_em() RETURNS TRIGGER
    LANGUAGE plpgsql AS
$$
BEGIN
    NEW.atualizado_em := NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_usuario_atualizado_em
    BEFORE UPDATE ON usuario
    FOR EACH ROW
EXECUTE FUNCTION fn_usuario_atualizado_em();

-- Trigger 2: especialização total de usuario (psicologo e/ou gestor), verificada no COMMIT
CREATE FUNCTION fn_usuario_total() RETURNS TRIGGER
    LANGUAGE plpgsql AS
$$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM psicologo WHERE usuario_id = NEW.id)
       AND NOT EXISTS (SELECT 1 FROM gestor WHERE usuario_id = NEW.id) THEN
        RAISE EXCEPTION 'Usuário % precisa ser psicólogo e/ou gestor (especialização total)',
            NEW.id
            USING ERRCODE = '23514', CONSTRAINT = 'ck_usuario_especializacao';
    END IF;
    RETURN NULL;
END;
$$;

CREATE CONSTRAINT TRIGGER trg_usuario_total
    AFTER INSERT ON usuario
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
EXECUTE FUNCTION fn_usuario_total();

-- Trigger 3: garante consistência entre psicólogo da disponibilidade, especialidade, dia e janela
CREATE FUNCTION fn_agendamento_valida() RETURNS TRIGGER
    LANGUAGE plpgsql AS
$$
DECLARE
    v_psi_disp BIGINT;
    v_dia      dia_semana;
    v_ini      TIME;
    v_fim      TIME;
    v_psi_esp  BIGINT;
    v_dias     TEXT[] := ARRAY['SEGUNDA', 'TERCA', 'QUARTA', 'QUINTA', 'SEXTA', 'SABADO', 'DOMINGO'];
BEGIN
    SELECT psicologo_id, dia_semana, janela_hora_inicio, janela_hora_fim
      INTO v_psi_disp, v_dia, v_ini, v_fim
      FROM disponibilidade_agenda
     WHERE id = NEW.disponibilidade_id;

    SELECT psicologo_id
      INTO v_psi_esp
      FROM vinculo_especialidade_psicologo
     WHERE id = NEW.vinculo_especialidade_id;

    IF v_psi_disp IS DISTINCT FROM v_psi_esp THEN
        RAISE EXCEPTION 'Disponibilidade e especialidade pertencem a psicólogos diferentes'
            USING ERRCODE = '23514', CONSTRAINT = 'ck_agendamento_psicologo_divergente';
    END IF;

    IF v_dias[EXTRACT(ISODOW FROM NEW.data_agendamento)::INT] <> v_dia::TEXT THEN
        RAISE EXCEPTION 'A data % não corresponde ao dia % da disponibilidade',
            NEW.data_agendamento, v_dia
            USING ERRCODE = '23514', CONSTRAINT = 'ck_agendamento_dia_semana';
    END IF;

    IF NEW.hora_inicio < v_ini OR NEW.hora_fim > v_fim THEN
        RAISE EXCEPTION 'Horário %-% fora da janela de disponibilidade %-%',
            NEW.hora_inicio, NEW.hora_fim, v_ini, v_fim
            USING ERRCODE = '23514', CONSTRAINT = 'ck_agendamento_fora_janela';
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_agendamento_valida
    BEFORE INSERT OR UPDATE OF disponibilidade_id, vinculo_especialidade_id,
        data_agendamento, hora_inicio, hora_fim
    ON agendamento
    FOR EACH ROW
EXECUTE FUNCTION fn_agendamento_valida();
