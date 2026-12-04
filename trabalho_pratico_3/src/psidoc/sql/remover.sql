-- Remove visões, tabelas, funções e tipos enumerados do esquema PsiDoc.
-- Executado por `psidoc banco criar --recriar` na mesma transação que recria o esquema:
-- se a recriação falhar, nada é removido.

DROP VIEW IF EXISTS
    v_financeiro_mensal_psicologo,
    v_agenda_detalhada,
    v_paciente_detalhado;

DROP TABLE IF EXISTS
    evolucao_psicologica,
    sessao_atendimento,
    pagamento,
    agendamento,
    vinculo_psicologo_paciente,
    disponibilidade_agenda,
    vinculo_especialidade_psicologo,
    especialidade,
    gestor,
    psicologo,
    usuario,
    vinculo_paciente_responsavel,
    responsavel_legal,
    prontuario,
    paciente,
    endereco
CASCADE;

DROP FUNCTION IF EXISTS
    fn_agendamento_valida(),
    fn_usuario_total(),
    fn_usuario_atualizado_em()
CASCADE;

DROP TYPE IF EXISTS
    dia_semana,
    status_presenca,
    forma_pagamento,
    status_pagamento,
    status_prontuario,
    status_agendamento,
    parentesco,
    genero
CASCADE;
