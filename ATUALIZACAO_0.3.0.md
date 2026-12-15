# Waitsowi 0.3.0 — integração e publicação

Esta candidata consolida a ajuda offline bilíngue, Energia Acumulada, a recuperação de Ganho, a generalização do eixo Signal1D, os testes obrigatórios no CI e a correção dos valores padrão de corte da aquisição. A versão interna permanece 0.3.0; RC4 identifica o pacote de avaliação, não uma tag oficial.

## 1. Integração segura

Preserve o repositório `.git`, as credenciais privadas fora do projeto e as alterações locais ainda não integradas. O pacote inclui os workflows e a chave pública; confira sua correspondência com a configuração de assinatura do GitHub. Não use `rsync --delete`.

Na raiz do repositório, confira `git status` e trabalhe em uma branch de integração que contenha as alterações da versão 0.3.0. Se necessário, crie uma branch a partir desse estado após preservar as alterações locais:

```bash
git switch -c release/0.3.0
PATCH=$(mktemp -d)
tar -xzf ~/Downloads/waitsowi_0_3_0_rc4.tar.gz -C "$PATCH"
rsync -av --dry-run "$PATCH/" ./
# Após conferir a lista:
rsync -av "$PATCH/" ./
git status --short
git diff --stat
git diff --check
```

## 2. Validação local

Use Python 3.12 preferencialmente (os scripts que importam tomllib exigem pelo menos 3.11). A exigência declarada no pyproject e o lockfile foram mantidos nesta revisão.

```bash
uv lock --check
uv sync --locked
uv pip check
uv run --locked python scripts/nova_versao.py --check
uv run --locked python scripts/verifica_documentacao.py
uv run --locked python src/waitsowi/main.py --release-self-test
uv run --locked python scripts/testes_cientificos.py
uv run --locked python scripts/verifica_versao.py
uv run --locked python src/waitsowi/main.py
```

A revisão RC5 executou 72 testes automatizados com sucesso e verificou 41 tópicos bilíngues sem erros, no ambiente de avaliação (não necessariamente idêntico ao lockfile). Repita os testes localmente. Teste Ajuda, F1, menu contextual, troca PT/EN (reabra a ajuda após mudar o idioma), Ganho, Energia Acumulada, abertura de diagramas e arquivos experimentais HDF5. O visualizador offline suporta títulos, parágrafos e listas, não toda a sintaxe Markdown.

### Metadados e limitações

Os novos objetos Signal1D têm `fc_pa = 20.0` Hz e `fc_pb = 5000.0` Hz por padrão. Esses campos são metadados, não filtros digitais. Arquivos existentes mantêm seus valores explícitos; não faça inversão automática sem conferir os registros de aquisição. Arquivos antigos sem `fc_pa`, `fc_pb` ou `ganho_amplificador` ainda podem ser rejeitados: a migração retroativa não foi implementada nesta revisão. Arquivos sem os campos de eixo são aceitos com os valores padrão/inferidos. Valide a coleção de dados históricos antes de publicar.

## 3. Pull Request

Após revisar as diferenças, adicione somente os arquivos pretendidos e confira o conteúdo preparado:

```bash
git add -A
git diff --cached --stat
git diff --cached --check
git commit -m "fix: finalize Waitsowi 0.3.0 metadata and documentation"
git push -u origin release/0.3.0
gh pr create --base main --head release/0.3.0 --title "Waitsowi 0.3.0" --body "Scientific regression tests, corrected cutoff defaults and documentation."
gh pr checks --watch
```

Não ignore falhas. O CI executa obrigatoriamente a suíte científica em Ubuntu e Windows. A versão já é 0.3.0: não execute novamente o comando de incremento. Faça merge pelo GitHub após aprovação dos checks e resolução das pendências relevantes.

## 4. Build e release

Após merge:

```bash
git switch main
git pull --ff-only
git status --short
SHA=$(git rev-parse HEAD)
gh workflow run build.yml --ref main
gh run list --workflow build.yml --branch main --commit "$SHA" --limit 5
```

Valide os binários de Linux e Windows, inclusive ajuda offline e autoteste. Confira as licenças, chave pública, configuração da assinatura e demais itens de `docs/RELEASE_CHECKLIST.md`. Os builds e a assinatura não foram executados nesta revisão. Somente após os checks verdes e a validação manual:

```bash
uv run --locked python scripts/verifica_versao.py --release
```

Se a auditoria aprovar e a tag estiver livre:

```bash
git tag -a v0.3.0 -m "Waitsowi 0.3.0"
git push origin v0.3.0
gh run list --workflow release.yml --limit 5
```

Não reutilize tags publicadas. Confira a release, os instaladores, os hashes e as assinaturas. A presença de workflows não prova que a publicação ocorreu.

## Compatibilidade HDF5

Arquivos nativos de esquema 1 sem fc_pb, fc_pa ou ganho_amplificador são lidos com NaN nos campos ausentes. A origem do eixo ausente é zero e sua unidade é inferida pelo domínio. Os arquivos originais não são alterados pela leitura. O editor aceita nan para os três metadados de aquisição desconhecidos. Valide também arquivos históricos reais antes da publicação; os testes automatizados simulam arquivos antigos.
