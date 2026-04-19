import pytest
from deteccao import detectar_dados

TEXTO_MULTIPLOS = (
    "Carlos Eduardo, nascido em 20/05/1980, dono do CPF 123.123.123-12, "
    "compareceu ao local."
)

CHAVES_ESPERADAS = {"tipo", "valor", "inicio", "fim"}
TIPOS_VALIDOS = {"NOME", "CPF", "DATA"}


class TestContrato:
    """Garante que o retorno sempre respeita a estrutura esperada pelos outros módulos."""

    def test_retorna_lista(self):
        resultado = detectar_dados("Texto qualquer sem dados.")
        assert isinstance(resultado, list)

    def test_cada_item_e_dicionario(self):
        resultado = detectar_dados("CPF 111.222.333-44")
        for item in resultado:
            assert isinstance(item, dict)

    def test_dicionario_contem_todas_as_chaves(self):
        resultado = detectar_dados("CPF 111.222.333-44")
        for item in resultado:
            assert CHAVES_ESPERADAS == item.keys()

    def test_tipo_e_string_valida(self):
        resultado = detectar_dados(TEXTO_MULTIPLOS)
        for item in resultado:
            assert item["tipo"] in TIPOS_VALIDOS

    def test_valor_e_string(self):
        resultado = detectar_dados("CPF 111.222.333-44")
        for item in resultado:
            assert isinstance(item["valor"], str)

    def test_inicio_e_fim_sao_inteiros(self):
        resultado = detectar_dados("CPF 111.222.333-44")
        for item in resultado:
            assert isinstance(item["inicio"], int)
            assert isinstance(item["fim"], int)

    def test_inicio_menor_que_fim(self):
        resultado = detectar_dados("CPF 111.222.333-44")
        for item in resultado:
            assert item["inicio"] < item["fim"]

    def test_posicao_bate_com_slice_do_texto(self):
        texto = "O servidor com CPF 111.222.333-44 foi aprovado em 15/06/2025."
        for item in detectar_dados(texto):
            assert texto[item["inicio"]:item["fim"]] == item["valor"]

    def test_resultado_ordenado_por_posicao(self):
        resultado = detectar_dados(TEXTO_MULTIPLOS)
        posicoes = [item["inicio"] for item in resultado]
        assert posicoes == sorted(posicoes)

    def test_texto_original_nao_e_modificado(self):
        texto = "Maria da Silva, CPF 999.888.777-66, nascida em 01/01/1990."
        copia = texto
        detectar_dados(texto)
        assert texto == copia


class TestDetectarCPF:

    @pytest.mark.parametrize("texto,esperado", [
        ("CPF 111.222.333-44", "111.222.333-44"),
        ("portador do CPF: 000.000.000-00.", "000.000.000-00"),
        ("cpf 999.888.777-66 aprovado", "999.888.777-66"),
    ])
    def test_cpf_com_pontuacao(self, texto, esperado):
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) == 1
        assert cpfs[0]["valor"] == esperado

    @pytest.mark.parametrize("texto,esperado", [
        ("CPF 11122233344", "11122233344"),
        ("servidora de CPF 55566677788 foi aprovada", "55566677788"),
    ])
    def test_cpf_sem_pontuacao(self, texto, esperado):
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert any(c["valor"] == esperado for c in cpfs)

    def test_dois_cpfs_no_mesmo_texto(self):
        texto = (
            "O servidor portador do CPF 111.222.333-44 "
            "e a servidora de CPF 55566677788 foram aprovados."
        )
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) == 2
        valores = {c["valor"] for c in cpfs}
        assert "111.222.333-44" in valores
        assert "55566677788" in valores

    def test_cpf_no_inicio_do_texto(self):
        texto = "111.222.333-44 é o CPF do servidor."
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) >= 1
        assert cpfs[0]["inicio"] == 0

    def test_cpf_no_fim_do_texto(self):
        texto = "O CPF do servidor é 111.222.333-44"
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) == 1
        assert cpfs[0]["fim"] == len(texto)

    def test_posicao_aponta_para_valor_correto(self):
        texto = "Portador do CPF 123.456.789-00 aprovado."
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) == 1
        assert texto[cpfs[0]["inicio"]:cpfs[0]["fim"]] == "123.456.789-00"

    def test_sem_cpf_retorna_lista_vazia(self):
        cpfs = [e for e in detectar_dados("Não há nenhum CPF neste texto.") if e["tipo"] == "CPF"]
        assert cpfs == []


class TestDetectarData:

    @pytest.mark.parametrize("texto,esperado", [
        ("A licitação ocorrerá no dia 15/04/2026.", "15/04/2026"),
        ("Nascido em 01/01/1980.", "01/01/1980"),
        ("Data: 31/12/1999", "31/12/1999"),
    ])
    def test_data_formato_brasileiro(self, texto, esperado):
        datas = [e for e in detectar_dados(texto) if e["tipo"] == "DATA"]
        assert len(datas) == 1
        assert datas[0]["valor"] == esperado

    def test_duas_datas_no_mesmo_texto(self):
        texto = "Início em 01/03/2025 e término em 30/06/2025."
        datas = [e for e in detectar_dados(texto) if e["tipo"] == "DATA"]
        assert len(datas) == 2
        valores = {d["valor"] for d in datas}
        assert "01/03/2025" in valores
        assert "30/06/2025" in valores

    def test_posicao_aponta_para_valor_correto(self):
        texto = "Prazo final: 20/05/1980 para entrega."
        datas = [e for e in detectar_dados(texto) if e["tipo"] == "DATA"]
        assert len(datas) == 1
        assert texto[datas[0]["inicio"]:datas[0]["fim"]] == "20/05/1980"

    def test_sem_data_retorna_lista_vazia(self):
        datas = [e for e in detectar_dados("Não há nenhuma data neste texto.") if e["tipo"] == "DATA"]
        assert datas == []


class TestDetectarNomes:

    def test_nome_composto_identificado(self):
        texto = "A juíza Maria de Fátima assinou a sentença na vara criminal."
        nomes = [e for e in detectar_dados(texto) if e["tipo"] == "NOME"]
        assert any("Maria" in n["valor"] for n in nomes)

    def test_nome_simples_identificado(self):
        texto = "O servidor Carlos foi convocado para a reunião."
        nomes = [e for e in detectar_dados(texto) if e["tipo"] == "NOME"]
        assert len(nomes) >= 1

    def test_texto_sem_nomes_nao_lanca_excecao(self):
        nomes = [e for e in detectar_dados("O documento foi protocolado na secretaria.") if e["tipo"] == "NOME"]
        assert isinstance(nomes, list)

    def test_posicao_aponta_para_valor_correto(self):
        texto = "A servidora Ana Paula recebeu o prêmio."
        nomes = [e for e in detectar_dados(texto) if e["tipo"] == "NOME"]
        for nome in nomes:
            assert texto[nome["inicio"]:nome["fim"]] == nome["valor"]


class TestIntegracao:

    def test_cpf_com_e_sem_pontuacao(self):
        texto = (
            "O servidor portador do CPF 111.222.333-44 e a servidora "
            "de CPF 55566677788 foram aprovados."
        )
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        assert len(cpfs) == 2

    def test_data_formato_brasileiro(self):
        texto = "A licitação ocorrerá no dia 15/04/2026."
        datas = [e for e in detectar_dados(texto) if e["tipo"] == "DATA"]
        assert len(datas) == 1
        assert datas[0]["valor"] == "15/04/2026"

    def test_nome_via_ner(self):
        texto = "A juíza Maria de Fátima assinou a sentença na vara criminal."
        nomes = [e for e in detectar_dados(texto) if e["tipo"] == "NOME"]
        assert len(nomes) >= 1

    def test_multiplos_dados_no_mesmo_texto(self):
        tipos = {e["tipo"] for e in detectar_dados(TEXTO_MULTIPLOS)}
        assert "CPF" in tipos
        assert "DATA" in tipos
        assert "NOME" in tipos

    def test_entidades_nao_sobrepoem(self):
        resultado = detectar_dados(TEXTO_MULTIPLOS)
        intervalos = [(e["inicio"], e["fim"]) for e in resultado]
        for i, (a_ini, a_fim) in enumerate(intervalos):
            for j, (b_ini, b_fim) in enumerate(intervalos):
                if i != j:
                    assert not (a_ini < b_fim and b_ini < a_fim), (
                        f"Entidades {resultado[i]} e {resultado[j]} se sobrepõem"
                    )


class TestEntradaInvalida:

    def test_none_retorna_lista_vazia(self):
        assert detectar_dados(None) == []

    def test_string_vazia_retorna_lista_vazia(self):
        assert detectar_dados("") == []

    def test_apenas_espacos_retorna_lista_vazia(self):
        assert detectar_dados("     ") == []

    def test_apenas_newlines_retorna_lista_vazia(self):
        assert detectar_dados("\n\n\t\n") == []

    def test_texto_sem_dados_pessoais(self):
        assert detectar_dados("O processo foi deferido pelo colegiado.") == []

    def test_texto_muito_longo_nao_lanca_excecao(self):
        resultado = detectar_dados("Lorem ipsum sem dados pessoais. " * 500)
        assert isinstance(resultado, list)


class TestCasosBorda:

    def test_10_digitos_nao_e_cpf(self):
        cpfs = [e for e in detectar_dados("Código 1234567890 não é CPF.") if e["tipo"] == "CPF"]
        assert not any(e["valor"] == "1234567890" for e in cpfs)

    def test_data_formato_americano_ignorada(self):
        datas = [e for e in detectar_dados("Data: 2026-04-15 não detectada.") if e["tipo"] == "DATA"]
        assert all("2026-04-15" != d["valor"] for d in datas)

    def test_fracao_numerica_nao_e_data(self):
        datas = [e for e in detectar_dados("Versão 1/2 do documento.") if e["tipo"] == "DATA"]
        assert datas == []

    def test_texto_com_acentos_e_unicode(self):
        texto = "Ângela Müller e José Ávila compareceram à audiência em 10/10/2024."
        assert isinstance(detectar_dados(texto), list)

    def test_cpf_e_data_proximos_nao_interferem(self):
        texto = "CPF 123.456.789-00 emitido em 01/01/2000."
        cpfs = [e for e in detectar_dados(texto) if e["tipo"] == "CPF"]
        datas = [e for e in detectar_dados(texto) if e["tipo"] == "DATA"]
        assert len(cpfs) == 1
        assert len(datas) == 1
