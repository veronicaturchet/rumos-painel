# RUMOS · Painel de Acompanhamento de Investimentos

Página estática (HTML + planilhas). Não tem servidor nem banco de dados: o `index.html` lê as planilhas da pasta `bases/` toda vez que alguém abre o link.

## Estrutura

```
index.html                         painel (layout, cálculos e cadastros)
bases/
  De_CNPJ.xlsx                     de-para nome Britech → CNPJ
  Para_Carteiras Britech.xlsx      posição das carteiras (Britech)
  Para_Carteira RF.xlsx            títulos do Plano BD e do Duprev (vencimento, curva)
  Para_PA Carteiras.xlsx           performance attribution (Mês, Ano, 12M)
  Para_Retorno.xlsx                retornos e volatilidades por janela (Comdinheiro)
  Para_Retorno Mensal.xlsx         histórico de retorno mensal desde dez/2014 (Comdinheiro)
```

## Publicação (GitHub Pages)

- Link: https://veronicaturchet.github.io/rumos-painel/
- Configuração: Settings → Pages → Source: *Deploy from a branch* → branch `main`, pasta `/ (root)`.
- O arquivo vazio `.nojekyll` na raiz impede o GitHub de processar a pasta com Jekyll; não apague.
- A página tem `noindex` para não aparecer em buscadores, mas é aberta a quem tiver o link.

## Atualização semanal

1. Gere as planilhas como hoje, com **os mesmos nomes e o mesmo layout** (primeira aba, cabeçalho na linha 1).
2. Substitua os arquivos na pasta `bases/`.
3. Faça o commit e o push. Em poucos minutos o link já mostra os dados novos (o GitHub Pages guarda a página em cache por até 10 minutos; as planilhas são sempre lidas na versão mais nova).

A data de posição exibida no topo vem da coluna `Data` de `Para_Carteiras Britech.xlsx`.

## Atualização mensal

Depois do fechamento do mês, acrescente as linhas do mês em `Para_Retorno Mensal.xlsx` (aba `Sheet1`: Data, Codigo, Nome, Tipo, Retorno em decimal). Os códigos são os mesmos da `Para_Retorno`.

Quando a `Para_Retorno` vem sem as janelas de alguma série (por exemplo os benchmarks compostos do CD 15, CD 30 e CD 50), o painel calcula essas janelas a partir do histórico mensal, desde que ele já tenha o mês da data de posição.

## Cadastros (dentro do `index.html`)

Ficam no início do bloco de script, e só precisam mudar quando a estrutura dos investimentos mudar:

- `ATIVOS`: classes, fundos, benchmarks e a que classe cada um pertence.
- `SEM_CNPJ`: ativos da Britech que não têm CNPJ.
- `PERFIS`: carteira Britech de cada plano e perfil.
- `ALVO_CLASSE` e `BANDAS`: alocação-alvo por classe e bandas de rebalanceamento (PI 2027).
- `BENCH` e `OBJETIVO`: benchmark e objetivo de retorno de cada plano, perfil e classe.

Um fundo novo entra no painel quando é cadastrado em `ATIVOS` com o CNPJ formatado (00.000.000/0000-00).

## Convenções

- Diferença para o benchmark: relativa, (1 + retorno) / (1 + benchmark) − 1.
- Séries Morningstar não são usadas como benchmark.
- Fonte: Britech / Comdinheiro · Elaboração F3 Capital.
