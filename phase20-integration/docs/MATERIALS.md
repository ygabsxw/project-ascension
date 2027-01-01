# Matrizes do Ascension Core

Recursos lidos de `ascension-core-0.21.1-dev.jar`.
Para atualizar, execute `python3 phase20-integration/tools/materials.py --jar CAMINHO_DO_JAR`.
Os CSVs usam UTF-8 e IDs completos. Quantidades e FE correspondem ao lote básico.

- MATERIALS.csv inclui 206 itens e blocos com modelo de inventário.
- RECIPES.csv inclui 242 rotas JSON e industriais Java.
- EQUIPMENT.csv inclui 80 peças e ferramentas classificadas pelos tags vanilla.
- As rotas reversíveis de armazenamento constam em receitas e reciclagem. O consumo irreversível e os usos cruzados excluem essas rotas.
- Certificados são reutilizados nos processos indicados. A emissão exige o overlay inativo, estágio da equipe e ametista.
- A era indica a etapa de projeto do material ou da estação. Para equipamento, a família identifica o prefixo do registro. As peças passivas constam em uso_na_estrutura, separadas das receitas que consomem itens.
- A coluna de usos indiretos percorre até três etapas, sem compactação ou descompactação.
- O campo de automação descreve a rota identificada, sem comprovar transporte por terceiros.
- As substituições listadas na coluna de terceiros dependem do overlay inativo. A integração Silent Gear depende do mod e tem dados no próprio JAR.
- O fragmento ancestral depende do pacote opcional de recompensas de chefes.
- O grafo dos 82 objetivos próprios foi conferido contra os IDs da campanha e não contém ciclos ou referências ausentes.
- Referências de quests são ocorrências de IDs nos capítulos próprios e podem incluir ícones.
- O catálogo estático não comprova obtenção survival externa, interface ou renderização.

## Lacunas detectadas

Nenhuma lacuna de origem ou consumidor detectada pela análise estática.

## Integração pendente

A geração dos minérios ocorre em chunks novos pelo overlay. O primeiro certificado exige o bruto na mão, a era correspondente e uma ametista. O certificado final exige o Núcleo da Ascensão.
As referências de quests e scripts permanecem em `phase20-integration/overlay`. A instalação não ativa esses arquivos no pacote compartilhado. As rotas externas e as condições de mods precisam ser validadas no perfil isolado.
A tabela de geração e a evidência de biomas permanecem em MATERIAL_AUDIT.md. Consulte INDUSTRY.md e EQUIPMENT.md para operação e especializações.
