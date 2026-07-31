"""Testes básicos do pipeline: preenchimento de template, geração de PDF e
envio (mockado) para assinatura digital.
"""
import json
from pathlib import Path

import pytest
from docx import Document

from app.build_default_template import build as build_template
from app.config import settings
from app.models import ContractData
from app.pdf_generator import generate_pdf
from app.signature_service import SignatureClient
from app.template_filler import fill_template

DADOS_EXEMPLO = settings.data_dir / "exemplo_contrato.json"
TEMPLATE_PADRAO = settings.templates_dir / "contrato_prestacao_servico.docx"


@pytest.fixture(scope="module")
def contrato() -> ContractData:
    with open(DADOS_EXEMPLO, "r", encoding="utf-8") as f:
        return ContractData.from_dict(json.load(f))


@pytest.fixture(scope="module", autouse=True)
def garantir_template():
    if not TEMPLATE_PADRAO.exists():
        build_template()


def test_fill_template_substitui_placeholders(contrato, tmp_path):
    saida = tmp_path / "contrato_teste.docx"
    fill_template(TEMPLATE_PADRAO, saida, contrato.to_context())

    assert saida.exists()
    documento = Document(str(saida))
    texto_completo = "\n".join(p.text for p in documento.paragraphs)
    assert "{{" not in texto_completo
    assert contrato.contratante.nome in texto_completo
    assert contrato.contratada.nome in texto_completo


def test_generate_pdf_cria_arquivo(contrato, tmp_path):
    saida = tmp_path / "contrato_teste.pdf"
    resultado = generate_pdf(contrato, saida)

    assert resultado == saida
    assert saida.exists()
    assert saida.stat().st_size > 0


def test_signature_client_mock(contrato, tmp_path):
    pdf_path = tmp_path / "contrato_teste.pdf"
    generate_pdf(contrato, pdf_path)

    cliente = SignatureClient(mock=True)
    resultado = cliente.send_for_signature(pdf_path, contrato.signatarios, contrato.contrato_id)

    assert resultado.sucesso is True
    assert resultado.status == "aguardando_assinatura"
    assert contrato.contrato_id in resultado.documento_id
