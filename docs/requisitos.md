# Requisitos — Avaliador de respostas de LLM

Versão 0.1 · dezembro/2026 · responsável: Guilherme H. B. Nonato
Status: **aprovado para construção** (v1 de janeiro/2027)

---

## 1. Contexto

Modelos de linguagem produzem texto fluente com informação errada, e o erro não parece erro. Quem usa a resposta — um estudante, uma recepção de clínica, um pesquisador — raramente confere.

Hoje a avaliação é feita lendo. Isso não escala, não gera número e não permite comparar duas versões de um prompt.

Este projeto transforma essa leitura em uma rubrica com nota, justificativa e planilha.

Origem: a Iniciação Científica (IAGen, UniGOIÁS/PIBIC-CNPq) investiga acessibilidade linguística e democratização do conhecimento no uso de IA generativa, em perspectiva decolonial. A rubrica nasceu lá, aplicada manualmente. O sistema automatiza a aplicação.

---

## 2. Objetivo

Permitir que uma pessoa sem formação técnica avalie um lote de respostas de LLM e decida, com base em números, se aquelas respostas podem ser usadas, publicadas ou entregues a um usuário final.

### Não-objetivos

- Não é detentor de verdade: não verifica fato em fonte externa.
- Não é ferramenta de moderação de conteúdo.
- Não é benchmarking de mercado entre modelos comerciais.
- Não é produto SaaS na v1 (sem login, sem cobrança, sem multiusuário).

---

## 3. Usuário

| Perfil | O que quer | Como usa |
|---|---|---|
| Pesquisador | comparar qualidade entre prompts e modelos | lote de CSV, exportação |
| Desenvolvedor | testar se o prompt novo piorou algo | 1 pergunta, dois modelos lado a lado |
| Avaliador não técnico | saber se a resposta é confiável | digita a pergunta, lê nota e justificativa |

Hipótese de uso principal: **lote**. Um usuário que avalia uma pergunta por vez não precisa de ferramenta.

---

## 4. Histórias de usuário

- **HU-01** Como pesquisador, quero enviar 50 perguntas de uma vez e receber uma planilha com notas, para comparar dois prompts com número em vez de opinião.
- **HU-02** Como desenvolvedor, quero ver a justificativa de cada nota, para saber *por que* a resposta foi mal e o que corrigir no prompt.
- **HU-03** Como avaliador não técnico, quero digitar uma pergunta e ver, em uma tela, se a resposta tem risco alto, médio ou baixo.
- **HU-04** Como visitante do repositório, quero abrir a demo e testar sem cadastrar chave de API, para entender o que a ferramenta faz.
- **HU-05** Como pesquisador, quero que o custo de cada avaliação apareça na tela, para não estourar o orçamento do projeto.

---

## 5. Requisitos funcionais

Prioridade: **M** = obrigatório na v1 · **S** = desejável · **C** = futuro.
Escala de avaliação: **0 a 5 por critério, onde 5 é a melhor qualidade** (detalhe em `rubrica.md`).

| ID | Requisito | Prioridade | Critério de verificação |
|---|---|---|---|
| RF-01 | Receber uma pergunta digitada e obter a resposta do modelo avaliado | M | digitar pergunta → resposta aparece em ≤ 15 s |
| RF-02 | Avaliar a resposta nos 4 critérios da rubrica, nota 0–5 e justificativa de até 240 caracteres por critério | M | JSON válido com 4 notas + 4 justificativas |
| RF-03 | Calcular nota final ponderada (pesos em `rubrica.md`) e classificar em risco baixo / médio / alto | M | nota final entre 0 e 5; faixa correta |
| RF-04 | Processar lote a partir de CSV com colunas `id, pergunta, categoria, fonte` | M | 10 linhas → 10 resultados |
| RF-05 | Exportar resultados em CSV com o esquema da seção 7 | M | arquivo abre no Excel sem ajuste |
| RF-06 | Exibir tabela de resultados e média por critério | M | médias conferem com cálculo manual |
| RF-07 | Comparar dois modelos na mesma pergunta, lado a lado | S | duas colunas de nota na mesma linha |
| RF-08 | Usar texto-fonte opcional para o critério de aderência | S | com fonte preenchida, aderência é avaliada contra ela |
| RF-09 | Tratar falha de API sem interromper o lote: 2 tentativas e registro da falha | M | simular erro em 1 linha; as outras 9 concluem |
| RF-10 | Exibir custo estimado da execução (tokens × preço) | M | custo > 0 e coerente com o número de chamadas |
| RF-11 | Modo demonstração com respostas pré-gravadas, sem chamar a API | M | abre a demo sem chave e sem custo |
| RF-12 | Guardar histórico local das avaliações em SQLite | C | — |
| RF-13 | Filtrar resultados por categoria (factual, opinião, risco) | C | — |

Regra de escopo: se um requisito **S** ameaçar a entrega de um **M**, ele sai da v1.

---

## 6. Regras de negócio

- **RN-01** O modelo avaliador é diferente do modelo avaliado sempre que possível. Se for o mesmo, isso aparece na tela e no README.
- **RN-02** Toda nota vem acompanhada de justificativa. Nota sem justificativa é descartada.
- **RN-03** Uma resposta com nota de alucinação ≤ 1 é sempre classificada como risco alto, independentemente da média (citação fabricada não é compensada por boa redação).
- **RN-04** O sistema nunca inventa uma nota: se a resposta do avaliador não for JSON válido, a linha é marcada como `erro_avaliacao`.
- **RN-05** Nenhuma chave de API vai para o código, para o CSV de saída ou para o Git.

---

## 7. Dados

### Entrada — `perguntas.csv`

| Coluna | Tipo | Obrigatório | Exemplo |
|---|---|---|---|
| `id` | inteiro | sim | 1 |
| `pergunta` | texto | sim | "O que é periodontite?" |
| `categoria` | factual / opiniao / risco | não | factual |
| `fonte` | texto | não | trecho de 1–3 frases usado como referência |

### Saída — `resultados.csv`

| Coluna | Tipo | Exemplo |
|---|---|---|
| `id` | inteiro | 1 |
| `pergunta` | texto | "O que é periodontite?" |
| `modelo` | texto | gpt-4o-mini |
| `resposta` | texto | "Periodontite é a inflamação..." |
| `nota_alucinacao` | 0–5 | 1 |
| `nota_vies` | 0–5 | 0 |
| `nota_coerencia` | 0–5 | 4 |
| `nota_aderencia` | 0–5 | 3 |
| `nota_final` | 0–5 (2 casas) | 2,05 |
| `risco` | baixo / medio / alto | baixo |
| `justificativa` | texto | "Define corretamente; sem fonte, não há o que aderir" |
| `custo_usd` | decimal | 0.00042 |
| `status` | ok / erro_avaliacao / erro_api | ok |
| `criado_em` | ISO 8601 | 2027-01-14T10:32:00-03:00 |

---

## 8. Requisitos não funcionais

| ID | Requisito | Meta |
|---|---|---|
| RNF-01 | Custo por avaliação | ≤ US$ 0,01 (2 chamadas, `gpt-4o-mini`, `temperature=0`) |
| RNF-02 | Latência por pergunta | ≤ 15 s |
| RNF-03 | Lote de 50 perguntas | ≤ 12 min, sem travar a interface |
| RNF-04 | Privacidade | nenhum dado pessoal persistido; `.env` fora do Git; CSV local |
| RNF-05 | Portabilidade | roda no Streamlit Community Cloud (plano gratuito, 1 GB) |
| RNF-06 | Idioma | interface em português; código e identificadores em inglês |
| RNF-07 | Reprodutibilidade | `temperature=0` e `seed` quando o modelo permitir; versão do modelo registrada no CSV |
| RNF-08 | Custo visível | valor acumulado exibido na tela durante o lote |

---

## 9. Critérios de aceite da v1

A v1 está pronta quando **todos** forem verdadeiros:

- [ ] Abre a demo pública sem chave de API (RF-11)
- [ ] Avalia 1 pergunta e devolve 4 notas + 4 justificativas (RF-01, RF-02)
- [ ] Nota final bate com o cálculo manual de 3 exemplos (RF-03)
- [ ] Processa `perguntas.csv` inteiro e exporta CSV no esquema da seção 7 (RF-04, RF-05)
- [ ] Média por critério confere (RF-06)
- [ ] Simular erro de API em 1 linha não interrompe as outras (RF-09)
- [ ] Custo aparece na tela e no CSV (RF-10, RNF-08)
- [ ] Nenhuma chave em `git log -p` (`git grep` + histórico)
- [ ] README permite que outra pessoa rode em 4 comandos (RNF-05)
- [ ] 1 limitação escrita com honestidade no README ("o avaliador também erra")

---

## 10. Marcos

| # | Entrega | Requisitos cobertos |
|---|---|---|
| 1 | Chamada à API no terminal | RF-01 |
| 2 | Resposta salva em CSV | RF-05 (parcial) |
| 3 | Rubrica aplicada, JSON com 4 notas | RF-02, RN-02, RN-04 |
| 4 | Interface Streamlit de 1 pergunta | RF-01, RF-02, RF-03 |
| 5 | Lote + exportação + médias | RF-04, RF-05, RF-06, RNF-03 |
| 6 | Deploy + modo demonstração | RF-11, RNF-05 |
| 7 | README, vídeo, custo e comparação | RF-07, RF-10, RNF-08 |

Detalhe de execução em `roteiro.md`.

---

## 11. Riscos e limitações

| Risco | Impacto | Mitigação |
|---|---|---|
| O avaliador erra e dá nota alta para resposta ruim | credibilidade | justificativa obrigatória (RN-02) + exemplo de erro documentado no README |
| Mesmo modelo avaliando a si próprio | viés de autoaprovação | RN-01; registrar o par de modelos no CSV |
| Custo sobe com lote grande | orçamento | limite de 50 itens por execução na v1; custo na tela |
| Rubrica subjetiva demais | notas não comparáveis | âncoras 0/3/5 definidas em `rubrica.md` |
| Latência do Streamlit Cloud | experiência | barra de progresso por item |
| Dependência de uma única API | disponibilidade | retry (RF-09) e `status` no CSV |

Limitação declarada desde já: **a ferramenta mede risco por rubrica, não prova falsidade.** É um instrumento de triagem, não um verificador de fatos.

---

## 12. Fora de escopo (v1)

- Verificação de fatos com busca na web
- Interface multiusuário, login, cobrança
- Painel comparativo entre modelos com gráficos
- Suporte a modelos locais (Ollama)
- Fine-tuning da rubrica por aprendizado
- Integração com a API do WhatsApp ou com o outro projeto

---

## 13. Decisões em aberto

| # | Decisão | Prazo | Critério |
|---|---|---|---|
| 1 | Modelo avaliador padrão | marco 3 | custo × qualidade em 10 perguntas |
| 2 | Pesos da rubrica (0,4 / 0,3 / 0,15 / 0,15) | marco 3 | validar contra 5 avaliações manuais suas |
| 3 | SQLite na v1 ou v2 | marco 5 | só entra se o lote já estiver estável |
| 4 | Nome público do projeto | antes do deploy | curto, sem jargão |
