# Instalação do perfil marioriquee

## 1. Prepare o repositório de perfil

Use o repositório público https://github.com/marioriquee/marioriquee.
Se ele ainda não existir, crie-o em https://github.com/new com o nome exato
`marioriquee`, visibilidade Public e a opção de inicializar com README.

Não crie outro repositório com nome diferente: o GitHub só exibe o README de perfil
quando o nome do repositório é igual ao usuário.

## 2. Copie os arquivos (Windows / CMD)

Clone o repositório, caso ainda não tenha uma cópia local:

```cmd
git clone https://github.com/marioriquee/marioriquee.git
cd marioriquee
git status
```

Extraia o ZIP para uma pasta separada. Copie o conteúdo extraído (README.md,
assets, scripts e .github) para dentro da pasta clonada. No Explorador de
Arquivos, confira se a pasta .github foi copiada. Se existir um README anterior,
guarde uma cópia antes de substituí-lo. Não apague a pasta .git.

Dentro da pasta clonada:

```cmd
git add README.md assets scripts .github/workflows/stats.yml .github/workflows/snake.yml
git status
git commit -m "feat: atualizar perfil profissional"
git push
```

Se já existirem arquivos com os mesmos nomes, compare as diferenças antes
de substituir. Não é necessário copiar este guia para o repositório.

## 3. Ative as automações

1. No repositório, abra Settings > Actions > General.
2. Verifique se GitHub Actions está habilitado e se as ações de actions/checkout
   e Platane/snk são permitidas.
3. Em Workflow permissions, habilite Read and write permissions se a
   política do repositório exigir. Os dois workflows já declaram
   `contents: write`. Não é preciso permitir que Actions criem pull requests.
4. Abra Actions e selecione **Atualizar estatísticas do perfil**.
5. Clique em Run workflow na branch padrão e confirme.
6. Aguarde o sucesso. Repita para **Atualizar animação Snake**.
7. Abra https://github.com/marioriquee e atualize a página.

Os assets iniciais são placeholders legítimos, não gráficos inventados. Depois
da primeira execução, os workflows substituem os arquivos diretamente na branch
padrão. São executados novamente todos os dias, em horários separados.
Nenhum PAT, chave ou segredo pessoal precisa ser criado.

## Como funciona

- Estatísticas: script Python 3, sem bibliotecas externas, consulta o GitHub REST
  e GraphQL. Usa o token temporário do próprio workflow.
- Repositórios, estrelas e seguidores: dados públicos; estrelas são a soma dos
  repositórios públicos próprios.
- Commits e PRs: contribuições visíveis nos últimos 12 meses, não totais de carreira.
  O token padrão pode não enxergar contribuições privadas. Se GraphQL falhar,
  esses três indicadores mostram um traço, sem apresentar valores falsos.
- Linguagens: proporções por bytes de código, excluindo forks e o repo de perfil.
  Não são uma medida de habilidade profissional.
- Snake: ação Platane/snk/svg-only@v3, com dois SVGs para temas claro e escuro.
- Publicação: cada workflow salva somente seus SVGs; os dois compartilham um
  grupo de concorrência e não fazem force push.
- Os badges e cards são arquivos locais: nenhum serviço de renderização externo
  é consultado quando alguém abre o perfil.

## Se algo der errado

- Se uma imagem mostrar "Aguardando", confira o resultado na aba Actions.
- Se o workflow falhar por permissão, revise Settings > Actions > General e
  a proteção da branch. Se a política exigir PRs, adapte a publicação antes de
  executar; não desative proteções automaticamente.
- Se uma execução ficar pendente, aguarde a outra terminar. Execute manualmente
  novamente caso seja cancelada por concorrência.
- Se o perfil não aparecer, confirme que o repo é público, tem o nome exato
  marioriquee, e possui README.md na raiz da branch padrão.
- Se desejar editar suas competências ou remover Express/PM2/etc.,
  ajuste a lista no README e em scripts/generate_stats.py (função stack).
  Regere apenas a stack com:
  `python3 -c "from scripts.generate_stats import THEMES, stack, write; [write(f'stack-{t}.svg', stack(t)) for t in THEMES]"`
  (No Windows, use python no lugar de python3, se necessário).
- Os links de projetos vieram da conversa anterior; confira a existência e o nome
  dos repositórios antes de publicar. Não foram adicionados contatos fictícios.

## Referências

- https://github.com/iuricode/readme-template — inspiração de organização, modelos 03, 04 e 06.
- https://github.com/Platane/snk — geração da animação.
- https://github.com/actions/checkout — checkout no runner.
- https://docs.github.com/en/rest/repos/repos — endpoints de repositórios e linguagens.
- https://docs.github.com/en/graphql/reference/users — contribuições.
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository — permissões.

A versão usa as referências de versão major documentadas das actions. Para
repositórios com requisitos de segurança de supply chain, fixe-as a SHAs
completos verificados das versões desejadas.
