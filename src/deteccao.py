"""
Detecta dados pessoais (CPF, data e nome) em texto bruto.

Retorna a posição e o tipo de cada ocorrência sem alterar o texto original.
"""

import re
import spacy

_RE_CPF = re.compile(
    r"\d{3}\.\d{3}\.\d{3}-\d{2}"  # com pontuação: XXX.XXX.XXX-XX
    r"|\d{11}"                      # sem pontuação: 11 dígitos seguidos
)
_RE_DATA = re.compile(r"\b\d{2}/\d{2}/\d{4}\b")

_nlp = None


def _carregar_modelo() -> spacy.language.Language:
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("pt_core_news_sm")
    return _nlp


def _detectar_por_regex(texto: str, padrao: re.Pattern, tipo: str) -> list[dict]:
    entidades = []
    for match in padrao.finditer(texto):
        entidades.append({
            "tipo": tipo,
            "valor": match.group(),
            "inicio": match.start(),
            "fim": match.end(),
        })
    return entidades


def _detectar_nomes(texto: str) -> list[dict]:
    nlp = _carregar_modelo()
    doc = nlp(texto)
    entidades = []
    for ent in doc.ents:
        if ent.label_ == "PER":
            entidades.append({
                "tipo": "NOME",
                "valor": ent.text,
                "inicio": ent.start_char,
                "fim": ent.end_char,
            })
    return entidades


def detectar_dados(texto: str) -> list[dict]:
    """
    Detecta CPFs, datas e nomes de pessoas em um texto.

    Retorna lista de dicionários com tipo, valor, inicio e fim,
    ordenados pela posição de aparecimento. Retorna lista vazia para
    entrada nula ou em branco.

    >>> detectar_dados("CPF 111.222.333-44 em 01/01/2025")[0]["tipo"]
    'CPF'
    """
    if not texto or not texto.strip():
        return []

    entidades: list[dict] = []
    entidades.extend(_detectar_por_regex(texto, _RE_CPF, "CPF"))
    entidades.extend(_detectar_por_regex(texto, _RE_DATA, "DATA"))
    entidades.extend(_detectar_nomes(texto))

    entidades.sort(key=lambda e: e["inicio"])
    return entidades


if __name__ == "__main__":
    exemplos = [
        (
            "CPF com e sem pontuação",
            "O servidor portador do CPF 111.222.333-44 e a servidora de CPF "
            "55566677788 foram aprovados.",
        ),
        (
            "Data no formato brasileiro",
            "A licitação ocorrerá no dia 15/04/2026.",
        ),
        (
            "Nome de pessoa via NER",
            "A juíza Maria de Fátima assinou a sentença na vara criminal.",
        ),
        (
            "Múltiplos dados no mesmo texto",
            "Carlos Eduardo, nascido em 20/05/1980, dono do CPF 123.123.123-12, "
            "compareceu ao local.",
        ),
    ]

    for titulo, texto in exemplos:
        print(f"\n{'=' * 60}")
        print(f"Cenário : {titulo}")
        print(f"Texto   : {texto}")
        print("Resultado:")
        for ent in detectar_dados(texto):
            print(
                f"  [{ent['tipo']:4}] '{ent['valor']}' "
                f"(pos {ent['inicio']}–{ent['fim']})"
            )
