# Multiplayer — solo ou 1–4 jogadores

## Setup
Servidor dedicado NeoForge Java 21 com mesma versão de pack e mods comuns. Exportar server pack com dependências e configurações corretas; remover client-only mods do servidor conforme metadata; DH é opcional pelos lados, SSRD conforme requisitos reais. Não distribuir JAR protegido; installer/manifesto autorizado. Servidor local ou remoto separado do cliente quando possível; autenticação online-mode por padrão, whitelist, eula aceita pelo operador; não abrir porta publicamente nem enviar IP/credenciais sem autorização. Simple Voice Chat opcional com configuração UDP validada. Acesso dedicado sem depender de LAN.

## FTB e claims
- FTB Teams para equipe, FTB Quests e Chapters/KubeJS para estágios compartilhados, FTB Chunks claims/force-load limitados, Ultimine desde início, FTB Essentials para homes/TPA se desejado. Aeronautics: Claims para veículos; testar integração e permissão de equipe com sublevels.
- Meta inicial ajustável: 100–200 chunks claim por equipe; 8–16 force-loaded juntos para 1–2 pessoas; verificar impacto. Não tornar todos os chunks permanentes. Limitar entidades, chunkloaders de mods, máquinas aceleradas, sublevels abandonados; evitar despawn injusto de veículos.
- Uma equipe pode compartilhar base, armazenagem, quests, recompensa de progressão e recursos; bases separadas funcionam. Nenhuma missão obrigatória exige dois online. Lootr para loot individual se compatível; marcos globais/coletivos repetíveis. Morte, reconexão, team join/leave e reinício não perdem estágio ou chave indispensável. Evitar que convidado adiante outra equipe involuntariamente por transferência.
- Teleporte local permitido com limites; interdimensional depois da exploração legítima. Não permitir contornar marcos através de entrega de item/portais sem requisito quando gate realmente necessário.
- PvP desativado por padrão ou consensual; amigos podem operar veículos compartilhados. Proteção FTB estática e do Aero não garante segurança automaticamente; validar atravessar claims, desmontar e montar, inventário, controle de veículo e permissões.

## Saves e manutenção
Usar seed qualquer, congelar worldgen antes de iniciar mundo definitivo. Backup periódico automático configurado se ferramenta suportar, retenção razoável e teste de restauração em cópia; backup antes de qualquer atualização. Versionar configurações e scripts; saves não no Git. Não remover mods de estruturas/dimensões do mundo existente sem plano de migração. Testar mudança de registro, receitas, quests, LOD/SSRD e dados de sublevels. Nunca perguntar para apagar save; preferir cópia.

## Aceitação
Servidor inicia sem dependência cliente, dois jogadores reais conseguem conectar, montar equipe, compartilhar quest e era, claim/force-load, conduzir avião/submarino, abrir loot, viajar a planeta e retornar, reiniciar e verificar persistência. Solo executa mesma progressão. Se não houver segundo cliente, registrar pendência e passo manual em vez de afirmar testado.
