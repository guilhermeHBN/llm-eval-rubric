# Roteiro de construção

Sete passos. Cada um termina com algo que roda. **Não avance com o anterior quebrado.**

Regra de leitura: em cada passo você abre **uma** página de documentação — a do que vai digitar agora. Não existe estudar a biblioteca inteira antes.

| Passo | Entrega | Tempo | Requisitos |
|---|---|---|---|
| 1 | Chamada à API no terminal | 2h | RF-01 |
| 2 | Resposta salva em CSV | 1h | RF-05 |
| 3 | Rubrica aplicada, JSON com 4 notas | 3h | RF-02, RN-02, RN-04 |
| 4 | Tela de 1 pergunta | 3h | RF-01, RF-02, RF-03 |
| 5 | Lote + exportação + médias | 4h | RF-04, RF-05, RF-06 |
| 6 | Deploy + modo demonstração | 3h | RF-11, RNF-05 |
| 7 | README, vídeo, custo | 3h | RF-07, RF-10, RNF-08 |

Total: ~19h. Com imprevisto, 25h.

---

## Passo 1 — Chamar a API no terminal (2h)

**Objetivo:** fazer uma pergunta ao modelo e ver a resposta escrita na tela.

**Antes:** criar o ambiente.

```powershell
cd C:\Users\lupus\Desktop\Programação\llm-eval-rubric
uv venv --python 3.13
.\.venv\Scripts\Activate.ps1
uv pip install openai python-dotenv
```

`.env` (copie de `.env.example` e preencha):
```
OPENAI_API_KEY=sk-...
```

**O que escrever:** um script que lê a chave do `.env`, cria o cliente, envia `"O que é periodontite?"` com `temperature=0` e imprime a resposta.

**O que ler:** página *Quickstart* da API da OpenAI. Só isso.

**Teste:** `python marco1.py` imprime um parágrafo em português.

**Pronto quando:** você rodar duas vezes a mesma pergunta e receber respostas praticamente iguais (prova de que `temperature=0` funciona).

**Erro comum:** `ModuleNotFoundError: openai` → o venv não está ativado. `where python` deve apontar para `.venv`.

---

## Passo 2 — Salvar em CSV (1h)

**Objetivo:** registrar pergunta, resposta, modelo e data em `resultados.csv`.

**O que escrever:** usar `csv.DictWriter`, com `encoding="utf-8"`. Cabeçalho igual ao esquema da seção 7 de `requisitos.md` — deixe as colunas de nota vazias por enquanto.

**Teste:** rodar 3 perguntas; o arquivo abre no Excel com acentuação correta e 3 linhas.

**Pronto quando:** o CSV tiver as 14 colunas do esquema, mesmo que metade esteja vazia.

**Por que isso importa:** a partir daqui, cada passo acrescenta colunas. Se o esquema estiver errado agora, você refaz tudo depois.

---

## Passo 3 — Aplicar a rubrica (3h)

**Objetivo:** segunda chamada ao modelo que devolve JSON com 4 notas e 4 justificativas.

**O que escrever:**
1. O prompt da seção 8 de `rubrica.md`, em uma constante.
2. Uma chamada com `response_format={"type": "json_object"}`.
3. `json.loads` do conteúdo.
4. Cálculo da nota final com os pesos (função separada — é a parte que você vai testar mais).
5. Classificação de risco.

**Teste obrigatório:** rode com a pergunta e a resposta do exemplo da seção 7 de `rubrica.md`. O resultado tem que dar **2,20 e risco alto**. Se der diferente, o erro está no cálculo ou no prompt — não na rubrica.

**Pronto quando:** você rodar 5 respostas (2 boas, 2 ruins, 1 duvidosa) e as notas fizerem sentido para você, que é o autor da rubrica.

**Erro comum:** o modelo devolve texto antes do JSON. Solução: `response_format` + instrução "responda apenas JSON" + um `try/except` que marca `status = erro_avaliacao` (RN-04).

---

## Passo 4 — Tela de uma pergunta (3h)

**Objetivo:** digitar a pergunta no navegador e ver nota, risco e justificativas.

**O que escrever:** `app.py` com Streamlit — `st.text_input`, `st.button`, `st.metric` para a nota final, `st.dataframe` para os critérios.

**O que ler:** *Get started* do Streamlit. Só a página inicial.

**Teste:** `streamlit run app.py` abre, você digita, aparece o resultado.

**Pronto quando:** a tela mostra nota final, classificação de risco e as 4 justificativas — e você consegue explicar cada número em voz alta.

**Cuidado:** não coloque lógica de negócio no `app.py`. Cálculo e chamada de API ficam em módulos separados; a tela só exibe. Isso é o que permite testar sem abrir o navegador.

---

## Passo 5 — Lote (4h)

**Objetivo:** avaliar `perguntas.csv` inteiro e exportar.

**O que escrever:**
1. Leitura do CSV com `pandas.read_csv`.
2. Loop com `st.progress` e `st.status` por item.
3. `try/except` por linha: falhou, registra `status = erro_api` e segue (RF-09).
4. `st.download_button` com o CSV final.
5. Tabela de médias por critério.

**Teste:** rodar as 10 perguntas de exemplo. Depois, quebrar a chave de API de propósito e rodar de novo: as 10 linhas devem sair com `erro_api` e a tela não pode travar.

**Pronto quando:** o arquivo exportado tiver as 14 colunas preenchidas e abrir no Excel sem ajuste.

**Custo:** 10 perguntas × 2 chamadas ≈ US$ 0,005 com `gpt-4o-mini`. Se der mais de US$ 0,05, você está usando modelo caro ou prompt gigante.

---

## Passo 6 — Deploy e modo demonstração (3h)

**Objetivo:** URL pública que qualquer pessoa abre.

**O que fazer:**
1. Subir para o GitHub (repositório **público** — este projeto é portfólio).
2. Streamlit Community Cloud → *New app* → escolher o repositório → `app.py`.
3. Cadastrar `OPENAI_API_KEY` em *Settings → Secrets* (nunca no código).
4. Implementar RF-11: um botão "ver exemplo" que carrega respostas pré-gravadas de um JSON, sem chamar a API.

**Teste:** abrir a URL no celular, em 4G, sem estar logado. Funcionar.

**Pronto quando:** um desconhecido consegue entender o que a ferramenta faz em 30 segundos, sem chave e sem custo.

**Erro comum:** funciona local e quebra no deploy → variável de ambiente não cadastrada em *Secrets*.

---

## Passo 7 — Documentação e vídeo (3h)

**Objetivo:** o repositório passa a vender o projeto sozinho.

**O que escrever:**
- `README.md` final: problema, GIF de 15s, stack, como rodar em 4 comandos, decisões, limitações, resultado de uma execução real.
- Seção **"O que eu faria diferente"** — 3 linhas honestas.
- Vídeo de 90s (Loom): pergunta → resposta → nota → risco alto em uma resposta inventada.

**Pronto quando:**
- [ ] Alguém clona e roda seguindo só o README
- [ ] Existe URL pública e vídeo
- [ ] Existe uma limitação escrita com honestidade
- [ ] Existe uma decisão técnica justificada ("usei X e não Y porque...")
- [ ] `git log` é legível (7 commits descritivos, não 40 "update")

---

## Depois

Com o projeto no ar: atualizar o CV (trocar "em desenvolvimento" por "concluído"), fixar o repositório no perfil do GitHub e usar o mesmo esquema no projeto do WhatsApp.

O passo 3 é o mais importante da lista. Se a rubrica estiver certa, o resto é encanamento.
