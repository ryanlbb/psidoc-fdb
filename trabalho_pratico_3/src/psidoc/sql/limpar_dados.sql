-- Apaga todos os dados e reinicia as sequências IDENTITY.
-- Executado por `psidoc banco povoar --limpar` na mesma transação da nova carga:
-- se a carga falhar, os dados anteriores permanecem intactos.

TRUNCATE evolucao_psicologica,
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
RESTART IDENTITY CASCADE;
