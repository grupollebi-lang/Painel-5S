# Painel 5S · Grupo LLE

Painel online das avaliações do check list 5S (board monday **FOR-5S-001 – Check list 5S – Avaliação diária**).

## Como funciona
- `.github/workflows/atualizar.yml` roda a cada 15 minutos, lê o board pelo token guardado no segredo `MONDAY_TOKEN` e grava `data.json`.
- `index.html` lê o `data.json` a cada 2 minutos — o painel se atualiza sozinho.
- O token do monday nunca aparece na página.

## Configuração (uma vez)
1. monday → foto do perfil → Developers → My access tokens → copiar o token.
2. GitHub → Settings → Secrets and variables → Actions → New repository secret → nome `MONDAY_TOKEN`, colar o token.
3. Actions → "Atualizar dados do monday" → Run workflow.
4. Settings → Pages → Deploy from a branch → `main` / root.

## Regras de cálculo
Conformidade = Atende / (Atende + Não atende) x 100. "Não aplicável" fica fora da conta. Parâmetros (faixas de cor, intervalo de leitura) no bloco `CONFIG` do `index.html`.
