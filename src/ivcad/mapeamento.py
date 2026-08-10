"""Mapeamento de campos do Cadastro Único → indicadores do IVCAD.

Source of truth único que documenta, para cada um dos 40 indicadores,
qual(is) coluna(s) do Cadastro Único são utilizadas e a regra de cálculo.

Estrutura:
    MAPEAMENTO: dict[str, dict]
        Chave = código do indicador (ex.: "NC1")
        Valor = {
            "dimensao": str,
            "descricao": str,
            "campos": list[str],       # colunas do .parquet necessárias
            "regra": str,              # descrição textual da condição
        }
"""

from typing import Final
from typing_extensions import NotRequired, TypedDict

VERSAO_METODOLOGIA_OFICIAL: Final[str] = "1.0.6"
REFERENCIA_FICHA_IN084: Final[str] = (
    "https://wiki-sagi.mds.gov.br/home/DS/Cad/I/IN084"
)


class InfoIndicador(TypedDict):
    dimensao: str
    descricao: str
    campos: list[str]
    regra: str
    versao_oficial: NotRequired[str]
    status_metodologico: NotRequired[str]
    referencia: NotRequired[str]


MAPEAMENTO: dict[str, InfoIndicador] = {
    # ------------------------------------------------------------------
    # Dimensão 1: Necessidade de Cuidados (NC)
    # ------------------------------------------------------------------
    "NC1": {
        "dimensao": "NC",
        "descricao": "Presença de criança de 0 a 3 anos",
        "campos": ["d.cod_familiar_fam", "d.ref_cad", "p.dta_nasc_pessoa"],
        "regra": "1 se existir membro com idade entre 0 e 3 anos; caso contrário, 0.",
    },
    "NC2": {
        "dimensao": "NC",
        "descricao": "Presença de criança de 0 a 6 anos",
        "campos": ["d.cod_familiar_fam", "d.ref_cad", "p.dta_nasc_pessoa"],
        "regra": "1 se existir membro com idade entre 0 e 6 anos; caso contrário, 0.",
    },
    "NC3": {
        "dimensao": "NC",
        "descricao": "Presença de criança de 0 a 12 anos",
        "campos": ['d.cod_familiar_fam', 'd.ref_cad', 'p.dta_nasc_pessoa'],
        "regra": '1 se existir membro com idade entre 0 e 12 anos.',
    },
    "NC4": {
        "dimensao": "NC",
        "descricao": "Presença de pessoa com alguma deficiência",
        "campos": ['p.cod_deficiencia_memb'],
        "regra": '1 se existir pessoa com deficiência.',
    },
    "NC5": {
        "dimensao": "NC",
        "descricao": "Presença de idoso de 60 anos ou mais",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa'],
        "regra": '1 se existir membro com 60 anos ou mais.',
    },
    "NC6": {
        "dimensao": "NC",
        "descricao": "Metade ou menos dos membros está em idade adulta (18 a 59 anos)",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa'],
        "regra": '1 se a proporção de membros de 18 a 59 anos for menor ou igual a 50%.',
    },
    "NC7": {
        "dimensao": "NC",
        "descricao": (
            "Metade ou menos dos membros é do sexo feminino e está em idade "
            "adulta (18 a 59 anos) e possuem membros com idade até 12 anos, "
            "com 60 anos ou mais, ou pessoa com deficiência"
        ),
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_sexo_pessoa', 'p.cod_deficiencia_memb'],
        "regra": '1 se houver criança/idoso/deficiência e a proporção de mulheres adultas for menor ou igual a 50%.',
    },
    # ------------------------------------------------------------------
    # Dimensão 2: Desenvolvimento na Primeira Infância (DPI)
    # ------------------------------------------------------------------
    "DPI1": {
        "dimensao": "DPI",
        "descricao": "Possui criança de 4 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.ind_frequenta_escola_memb'],
        "regra": '1 se existir criança de 4 a 6 anos fora da escola.',
    },
    "DPI2": {
        "dimensao": "DPI",
        "descricao": "Possui criança de 0 a 6 anos que não frequenta ou nunca frequentou creche/pré-escola/escola",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.ind_frequenta_escola_memb'],
        "regra": '1 se existir criança de 0 a 6 anos fora da escola.',
    },
    "DPI3": {
        "dimensao": "DPI",
        "descricao": "Possui criança de 0 a 6 anos que não seja filho ou enteado do responsável familiar",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_parentesco_rf_pessoa'],
        "regra": '1 se existir criança de 0 a 6 anos que não seja filho/enteado.',
    },
    # ------------------------------------------------------------------
    # Dimensão 3: Desenvolvimento de Crianças e Adolescentes (DCA)
    # ------------------------------------------------------------------
    "DCA1": {
        "dimensao": "DCA",
        "descricao": "Possui criança ou adolescente de 7 a 15 anos trabalhando",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa'],
        "regra": '1 se existir criança/adolescente de 7 a 15 anos trabalhando.',
    },
    "DCA2": {
        "dimensao": "DCA",
        "descricao": "Possui adolescente de 15 a 17 anos fora da escola",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.ind_frequenta_escola_memb'],
        "regra": '1 se existir adolescente de 15 a 17 anos fora da escola.',
    },
    "DCA3": {
        "dimensao": "DCA",
        "descricao": "Possui criança ou adolescente de 7 a 17 anos fora da escola",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.ind_frequenta_escola_memb'],
        "regra": '1 se existir pessoa de 7 a 17 anos fora da escola.',
    },
    "DCA4": {
        "dimensao": "DCA",
        "descricao": "Possui criança ou adolescente de 10 a 17 anos analfabeto",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_sabe_ler_escrever_memb'],
        "regra": '1 se existir pessoa de 10 a 17 anos analfabeta.',
    },
    "DCA5": {
        "dimensao": "DCA",
        "descricao": "Possui criança ou adolescente de 10 a 17 anos com mais de 2 anos de atraso escolar",
        "campos": ['d.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_curso_frequenta_memb', 'p.cod_ano_serie_frequenta_memb', 'p.cod_curso_frequentou_pessoa_memb', 'p.cod_ano_serie_frequentou_memb', 'p.cod_sabe_ler_escrever_memb'],
        "regra": '1 se existir pessoa de 10 a 17 anos com mais de 2 anos de defasagem escolar.',
    },
    # ------------------------------------------------------------------
    # Dimensão 4: Trabalho e Qualificação de Adultos (TQA)
    # ------------------------------------------------------------------
    "TQA1": {
        "dimensao": "TQA",
        "descricao": "Presença de adulto analfabeto ou analfabeto funcional",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa',
            'p.ind_frequenta_escola_memb', 'p.cod_sabe_ler_escrever_memb',
            'p.cod_curso_frequenta_memb', 'p.cod_ano_serie_frequenta_memb',
            'p.cod_curso_frequentou_pessoa_memb',
            'p.cod_ano_serie_frequentou_memb',
        ],
        "regra": '1 se existir adulto analfabeto ou analfabeto funcional.',
    },
    "TQA2": {
        "dimensao": "TQA",
        "descricao": "Presença de adulto sem ensino fundamental completo",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa',
            'p.ind_frequenta_escola_memb', 'p.cod_sabe_ler_escrever_memb',
            'p.cod_curso_frequenta_memb', 'p.cod_ano_serie_frequenta_memb',
            'p.cod_curso_frequentou_pessoa_memb',
            'p.cod_ano_serie_frequentou_memb',
        ],
        "regra": '1 se existir adulto sem ensino fundamental completo.',
    },
    "TQA3": {
        "dimensao": "TQA",
        "descricao": "Presença de adulto sem ensino médio completo",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa',
            'p.ind_frequenta_escola_memb', 'p.cod_sabe_ler_escrever_memb',
            'p.cod_curso_frequenta_memb', 'p.cod_ano_serie_frequenta_memb',
            'p.cod_curso_frequentou_pessoa_memb',
            'p.cod_ano_serie_frequentou_memb',
        ],
        "regra": '1 se existir adulto sem ensino médio completo.',
    },
    "TQA4": {
        "dimensao": "TQA",
        "descricao": "Nenhum adulto ocupado",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_trabalhou_memb',
            'p.cod_afastado_trab_memb',
        ],
        "regra": '1 se nenhum adulto estiver ocupado.',
    },
    "TQA5": {
        "dimensao": "TQA",
        "descricao": "Nenhum adulto ocupado no setor formal",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_trabalhou_memb',
            'p.cod_afastado_trab_memb', 'p.cod_principal_trab_memb',
        ],
        "regra": '1 se nenhum adulto ocupado estiver no setor formal.',
    },
    "TQA6": {
        "dimensao": "TQA",
        "descricao": "Nenhum adulto ocupado com rendimento do trabalho superior a 1 salário mínimo",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_trabalhou_memb',
            'p.cod_afastado_trab_memb', 'p.fx_renda_individual_808',
            'p.fx_renda_individual_805',
        ],
        "regra": '1 se nenhum adulto ocupado tiver rendimento superior a 1 salário mínimo.',
    },
    "TQA7": {
        "dimensao": "TQA",
        "descricao": "Nenhum adulto ocupado com rendimento do trabalho superior a 2 salários mínimos",
        "campos": [
            'd.ref_cad', 'p.dta_nasc_pessoa', 'p.cod_trabalhou_memb',
            'p.cod_afastado_trab_memb', 'p.fx_renda_individual_808',
            'p.fx_renda_individual_805',
        ],
        "regra": '1 se nenhum adulto ocupado tiver rendimento superior a 2 salários mínimos.',
    },
    # ------------------------------------------------------------------
    # Dimensão 5: Disponibilidade de Recursos (DR)
    # ------------------------------------------------------------------
    "DR1": {
        "dimensao": "DR",
        "descricao": "Família sem renda ou benefícios socioassistenciais",
        "campos": ['d.vlr_renda_total_fam', 'd.marc_pbf'],
        "regra": '1 se a família não tiver PBF e sua renda total for zero.',
    },
    "DR2": {
        "dimensao": "DR",
        "descricao": "Família em situação de pobreza mesmo considerando benefícios socioassistenciais",
        "campos": ['d.vlr_renda_media_fam', 'p.num_nis_pessoa_atual'],
        "regra": (
            '1 se a renda per capita, incluindo o valor agregado da folha externa '
            'do PBF por NIS, estiver na linha de pobreza.'
        ),
    },
    "DR3": {
        "dimensao": "DR",
        "descricao": "Família em situação de pobreza se não considerar benefício PBF",
        "campos": ['d.vlr_renda_media_fam'],
        "regra": '1 se a renda per capita estiver na linha de pobreza sem PBF.',
    },
    "DR4": {
        "dimensao": "DR",
        "descricao": "Família em situação de pobreza se não considerar benefícios (PBF e BPC)",
        "campos": ['d.vlr_renda_media_fam', 'p.num_nis_pessoa_atual'],
        "regra": (
            '1 se a renda per capita, abatido o valor agregado da folha externa '
            'do BPC por NIS, estiver na linha de pobreza.'
        ),
    },
    # ------------------------------------------------------------------
    # Dimensão 6: Condições Habitacionais (CH)
    # ------------------------------------------------------------------
    "CH1": {
        "dimensao": "CH",
        "descricao": "Domicílio particular improvisado ou situação de rua",
        "campos": [
            "d.cod_especie_domic_fam",
            "d.marc_sit_rua",
            "p.marc_sit_rua",
        ],
        "regra": (
            "CH1 = 1 se d.cod_especie_domic_fam = 2 (particular improvisado) "
            "OU d.marc_sit_rua = 1 (família em situação de rua) "
            "OU p.marc_sit_rua = 1 (pessoa em situação de rua); "
            "caso contrário CH1 = 0."
        ),
    },
    "CH2": {
        "dimensao": "CH",
        "descricao": "Densidade de mais de 3 moradores por dormitório",
        "campos": [
            "d.cod_especie_domic_fam",
            "d.marc_sit_rua",
            "p.marc_sit_rua",
            "d.qtd_pessoas_domic_fam",
            "d.qtd_comodos_dormitorio_fam",
        ],
        "regra": (
            "Regra I: se d.cod_especie_domic_fam = 3 (coletivo) → CH2 = 0. "
            "Regra II: se d.cod_especie_domic_fam = 2 (improvisado) OU "
            "d.marc_sit_rua = 1 OU p.marc_sit_rua = 1 → CH2 = 1. "
            "Regra III (quando não se aplica I nem II): se "
            "d.qtd_pessoas_domic_fam / d.qtd_comodos_dormitorio_fam > 3 → CH2 = 1; "
            "caso contrário CH2 = 0."
        ),
    },
    "CH3": {
        "dimensao": "CH",
        "descricao": "Família despende mais de 30% de sua renda pré-PBF com aluguel",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.val_desp_aluguel_fam", "d.vlr_renda_media_fam",
            "d.qtd_pessoas_domic_fam",
        ],
        "regra": (
            "Recebe 1 se for improvisado ou estiver em situação de rua; caso contrário, "
            "para domicílio permanente, recebe 1 se a renda familiar (renda per capita "
            "vezes quantidade de pessoas) for zero ou se o aluguel exceder 30% dela."
        ),
    },
    "CH4": {
        "dimensao": "CH",
        "descricao": "Família possui despesa com aluguel",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.val_desp_aluguel_fam", "d.vlr_renda_media_fam",
        ],
        "regra": (
            "Recebe 1 se for improvisado ou estiver em situação de rua; caso contrário, "
            "para domicílio permanente, recebe 1 se a renda per capita for zero ou se "
            "o valor da despesa com aluguel for maior que zero."
        ),
    },
    "CH5": {
        "dimensao": "CH",
        "descricao": "Domicílio sem parede nem piso com material permanente",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_material_piso_fam", "d.cod_material_domic_fam",
        ],
        "regra": (
            "Recebe 1 se for improvisado ou estiver em situação de rua; caso contrário, "
            "para domicílio permanente, piso em {1,3,7} e parede em {5,6,7,8}."
        ),
    },
    "CH6": {
        "dimensao": "CH",
        "descricao": "Domicílio sem parede ou piso com material permanente",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_material_piso_fam", "d.cod_material_domic_fam",
        ],
        "regra": (
            "Recebe 1 se for improvisado ou estiver em situação de rua; caso contrário, "
            "para domicílio permanente, piso em {1,3,7} ou parede em {5,6,7,8}."
        ),
    },
    "CH7": {
        "dimensao": "CH",
        "descricao": "Domicílio sem acesso adequado à água de rede geral de distribuição",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_abaste_agua_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se a forma de abastecimento for 2, 3 ou 4; caso contrário, 0.",
    },
    "CH8": {
        "dimensao": "CH",
        "descricao": "Domicílio sem acesso adequado à água",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_abaste_agua_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se a forma de abastecimento for 4; caso contrário, 0.",
    },
    "CH9": {
        "dimensao": "CH",
        "descricao": "Domicílio sem banheiro ou sanitário",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_banheiro_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se d.cod_banheiro_domic_fam = 2; caso contrário, 0.",
    },
    "CH10": {
        "dimensao": "CH",
        "descricao": "Domicílio sem esgotamento sanitário adequado",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_banheiro_domic_fam", "d.cod_escoa_sanitario_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se houver banheiro e o escoamento for 3, 4, 5 ou 6; caso contrário, 0.",
    },
    "CH11": {
        "dimensao": "CH",
        "descricao": "Lixo não é coletado de forma direta",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_destino_lixo_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se o destino do lixo for 2, 3, 4, 5 ou 6; caso contrário, 0.",
    },
    "CH12": {
        "dimensao": "CH",
        "descricao": "Lixo não é coletado de forma direta ou indireta",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_destino_lixo_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se o destino do lixo for 3, 4, 5 ou 6; caso contrário, 0.",
    },
    "CH13": {
        "dimensao": "CH",
        "descricao": "Domicílio sem acesso à eletricidade com medidor",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_iluminacao_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se a iluminação for 3, 4, 5 ou 6; caso contrário, 0.",
    },
    "CH14": {
        "dimensao": "CH",
        "descricao": "Domicílio sem acesso à eletricidade",
        "campos": [
            "d.cod_especie_domic_fam", "d.marc_sit_rua", "p.marc_sit_rua",
            "d.cod_iluminacao_domic_fam",
        ],
        "regra": "Recebe 1 se for improvisado/rua ou se a iluminação for 4, 5 ou 6; caso contrário, 0.",
    },
}

_STATUS_POR_INDICADOR: Final[dict[str, str]] = {
    **{codigo: "equivalente_sob_documentacao" for codigo in (
        "NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7",
        "DPI1", "DPI2", "DPI3", "DCA1", "DCA2", "DCA3", "DCA4",
        "DCA5", "TQA1", "TQA2", "TQA3", "TQA4",
        "DR1", "DR3",
    )},
    "TQA5": "equivalente_na_versao_1_0_6",
    "TQA6": "adaptado_faixas_de_renda_CECAD",
    "TQA7": "adaptado_faixas_de_renda_CECAD",
    "DR2": "dependente_de_fonte_externa_publica",
    "DR4": "dependente_de_fonte_externa_publica",
    **{f"CH{i}": "adaptado_situacao_de_rua_CECAD" for i in range(1, 15)},
}

for _codigo, _info in MAPEAMENTO.items():
    _info["versao_oficial"] = VERSAO_METODOLOGIA_OFICIAL
    _info["status_metodologico"] = _STATUS_POR_INDICADOR[_codigo]
    _info["referencia"] = REFERENCIA_FICHA_IN084
