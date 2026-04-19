# TCC: Sistema de Anonimização de Dados Pessoais

Repositório do nosso TCC em Ciência de Dados pela Univesp. O grupo tem 6 integrantes e estamos desenvolvendo o projeto em módulos paralelos.

## O que o sistema faz

Recebe textos de fontes públicas (Diários Oficiais, Portal da Transparência) e usa PLN para localizar e mascarar dados pessoais como nomes, CPFs e datas. A substituição é feita por tags genéricas do tipo `[NOME]`, `[CPF]`, `[DATA]`, preservando o restante do texto intacto.

A motivação é mostrar que dá pra automatizar isso de forma razoavelmente simples, sem precisar revisar manualmente cada documento.

## Módulos planejados

| Módulo | Status |
|---|---|
| Base de Dados (coleta e anotação manual) | em andamento |
| **Detecção** (Regex + spaCy NER) | **pronto** |
| Anonimização (aplica as tags no texto) | pendente |
| Interface Web (Streamlit) | pendente |

## Como rodar na sua máquina

### Pré-requisitos

- Python 3.10+
- pip

### Instalação

```bash
pip install -r requirements.txt
python -m spacy download pt_core_news_sm
```

### Demonstração do módulo de detecção

```bash
python src/deteccao.py
```

Roda 4 cenários de exemplo no terminal: CPF com e sem pontuação, data no formato brasileiro, nome via NER e um texto com os três tipos juntos.

### Testes

```bash
pytest tests/
```

A suíte cobre contrato da função, cada tipo de entidade separadamente, casos de borda e integração. Útil pra garantir que nada quebrou ao mexer no código.

## Limitações conhecidas (fase MVP)

O módulo atual usa o `pt_core_news_sm`, que é o modelo menor do spaCy para português. Ele erra em nomes menos comuns e em nomes no início de frase sem contexto suficiente. Isso é esperado para esta fase: o TCC vai comparar essa baseline contra modelos mais robustos como BERTimbau e mBERT com fine-tuning, então medir os erros aqui faz parte do plano.

CPFs sem pontuação (11 dígitos seguidos) podem ser confundidos com outros números — limitação inerente ao Regex puro, que também será endereçada nas abordagens seguintes.

Datas são detectadas apenas no formato `DD/MM/AAAA`, que é o padrão nos documentos públicos brasileiros que o projeto usa como corpus.
