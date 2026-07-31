"""Gera um template .docx padrão de Contrato de Prestação de Serviços.

Executar uma única vez (ou sempre que quiser recriar o template padrão):
    python -m app.build_default_template
"""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from app.config import settings


def build() -> None:
    doc = Document()

    titulo = doc.add_heading("CONTRATO DE PRESTAÇÃO DE SERVIÇOS", level=1)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph("Contrato nº {{contrato_id}}")

    doc.add_paragraph(
        "Pelo presente instrumento particular, de um lado "
        "{{contratante_nome}}, inscrito(a) sob o documento {{contratante_documento}}, "
        "com endereço em {{contratante_endereco}}, e-mail {{contratante_email}}, "
        "doravante denominado(a) CONTRATANTE, e de outro lado "
        "{{contratada_nome}}, inscrito(a) sob o documento {{contratada_documento}}, "
        "com endereço em {{contratada_endereco}}, e-mail {{contratada_email}}, "
        "doravante denominado(a) CONTRATADA, têm entre si justo e contratado o "
        "seguinte:"
    )

    doc.add_heading("Cláusula 1ª - Do Objeto", level=2)
    doc.add_paragraph("O presente contrato tem como objeto: {{objeto}}.")

    doc.add_heading("Cláusula 2ª - Do Valor e Forma de Pagamento", level=2)
    doc.add_paragraph(
        "Pelos serviços prestados, a CONTRATANTE pagará à CONTRATADA o valor de "
        "{{valor}}, na seguinte forma: {{forma_pagamento}}."
    )

    doc.add_heading("Cláusula 3ª - Do Prazo", level=2)
    doc.add_paragraph("O presente contrato vigorará pelo prazo de {{prazo}}.")

    doc.add_heading("Cláusula 4ª - Do Foro", level=2)
    doc.add_paragraph(
        "Fica eleito o foro da comarca de {{foro}} para dirimir quaisquer dúvidas "
        "oriundas deste contrato."
    )

    doc.add_paragraph("\n{{cidade}}, {{data_assinatura}}.\n")

    assinatura = doc.add_paragraph()
    assinatura.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = assinatura.add_run(
        "\n_______________________________\nCONTRATANTE: {{contratante_nome}}"
        "\n\n_______________________________\nCONTRATADA: {{contratada_nome}}"
    )
    run.font.size = Pt(11)

    settings.templates_dir.mkdir(parents=True, exist_ok=True)
    destino = settings.templates_dir / "contrato_prestacao_servico.docx"
    doc.save(destino)
    print(f"Template padrão criado em: {destino}")


if __name__ == "__main__":
    build()
