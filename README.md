# Avaliador de respostas de LLM

Aplicação que mede **alucinação, viés, coerência e aderência à fonte** em respostas de modelos de linguagem, aplicando uma rubrica de 4 critérios e devolvendo nota, justificativa e planilha.

Serve para responder uma pergunta que hoje é feita no achismo: *esta resposta pode ser usada por alguém que não vai conferir?*

**Status:** em desenvolvimento — v1 prevista para janeiro/2027.
Este repositório começa pela especificação: o que o sistema faz, o que não faz e como saber que está pronto.

---

## O que o sistema faz

1. Recebe uma pergunta (digitada ou vinda de um CSV com 10, 50, 200 perguntas).
2. Pede a resposta ao modelo avaliado (ex.: `gpt-4o-mini`).
3. Pede a um segundo modelo que aplique a rubrica naquela resposta, critério por critério, com nota de 0 a 5 e justificativa curta.
4. Calcula a nota final ponderada.
5. Mostra a tabela, a média por critério e permite baixar tudo em CSV.

## Para que serve

- **Pesquisa:** transformar avaliação qualitativa de texto gerado em número comparável (é o que a IC faz à mão).
- **Engenharia:** testar se a mudança de prompt melhorou ou piorou a qualidade, com dado em vez de impressão.
- **Uso real:** decidir se uma resposta automática pode ir para um paciente sem revisão humana.

## O que ele não faz

- Não substitui revisão humana. O avaliador é outro modelo: ele também erra.
- Não detecta alucinação com certeza — estima risco por rubrica.
- Não acessa a internet para checar fatos (v1).
- Não julga juridicamente nem clinicamente.

## Stack

Python 3.13 · OpenAI API · Streamlit · pandas · SQLite (histórico) · deploy no Streamlit Community Cloud

## Estrutura do repositório

```
llm-eval-rubric/
├── docs/
│   ├── requisitos.md      especificação completa
│   ├── rubrica.md         critérios, escalas e exemplos
│   └── roteiro.md         ordem de construção, passo a passo
├── perguntas.csv          lote de exemplo (10 perguntas)
├── exemplo_saida.csv      como a saída deve se parecer
├── .env.example
└── LICENSE
```

## Como rodar

Preenchido no passo 7 do `docs/roteiro.md`. Ainda não há código.

---

### English summary

An app that scores LLM answers for hallucination, bias, coherence and source adherence using a four-criterion rubric. It outputs a weighted score, a short justification and a CSV report. Built in Python with Streamlit and the OpenAI API; specification-first, code in progress (target: January 2027).

---

MIT License — ver `LICENSE`.
