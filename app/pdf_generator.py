"""Geração da versão final do contrato em PDF, usando FPDF (fpdf2).

Gera o PDF diretamente a partir dos dados do contrato (não depende de
conversores externos de docx para pdf), garantindo o mesmo conteúdo que foi
usado para preencher o template Word.
"""
from pathlib import Path

from fpdf import FPDF

from app.models import ContractData

MARGIN = 15


class ContractPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "CONTRATO DE PRESTAÇÃO DE SERVIÇOS", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Página {self.page_no()}", align="C")

    def texto(self, conteudo: str, align: str = "L") -> None:
        """multi_cell que sempre retorna o cursor para a margem esquerda,
        evitando que o fpdf2 "empurre" o X para a margem direita entre chamadas.
        """
        self.multi_cell(0, 7, conteudo, align=align, new_x="LMARGIN", new_y="NEXT")

    def clausula(self, titulo: str, corpo: str) -> None:
        self.set_font("Helvetica", "B", 11)
        self.texto(titulo)
        self.set_font("Helvetica", "", 11)
        self.texto(corpo)
        self.ln(3)


def generate_pdf(contract: ContractData, output_path: Path) -> Path:
    """Gera o PDF final do contrato e retorna o caminho do arquivo criado."""
    pdf = ContractPDF()
    pdf.set_margins(MARGIN, MARGIN, MARGIN)
    pdf.set_auto_page_break(auto=True, margin=MARGIN)
    pdf.add_page()

    pdf.set_font("Helvetica", "", 11)
    pdf.texto(f"Contrato nº {contract.contrato_id}")
    pdf.ln(2)

    preambulo = (
        f"Pelo presente instrumento particular, de um lado {contract.contratante.nome}, "
        f"inscrito(a) sob o documento {contract.contratante.documento}, com endereço em "
        f"{contract.contratante.endereco}, e-mail {contract.contratante.email}, doravante "
        f"denominado(a) CONTRATANTE, e de outro lado {contract.contratada.nome}, inscrito(a) "
        f"sob o documento {contract.contratada.documento}, com endereço em "
        f"{contract.contratada.endereco}, e-mail {contract.contratada.email}, doravante "
        f"denominado(a) CONTRATADA, tem entre si justo e contratado o seguinte:"
    )
    pdf.texto(preambulo)
    pdf.ln(3)

    pdf.clausula("Cláusula 1ª - Do Objeto", f"O presente contrato tem como objeto: {contract.objeto}.")
    pdf.clausula(
        "Cláusula 2ª - Do Valor e Forma de Pagamento",
        f"Pelos serviços prestados, a CONTRATANTE pagará à CONTRATADA o valor de "
        f"{contract.valor}, na seguinte forma: {contract.forma_pagamento}.",
    )
    pdf.clausula("Cláusula 3ª - Do Prazo", f"O presente contrato vigorará pelo prazo de {contract.prazo}.")
    pdf.clausula(
        "Cláusula 4ª - Do Foro",
        f"Fica eleito o foro da comarca de {contract.foro} para dirimir quaisquer dúvidas "
        f"oriundas deste contrato.",
    )

    pdf.ln(5)
    pdf.texto(f"{contract.cidade}, {contract.data_assinatura}.")
    pdf.ln(15)

    pdf.texto("_______________________________", align="C")
    pdf.texto(f"CONTRATANTE: {contract.contratante.nome}", align="C")
    pdf.ln(8)
    pdf.texto("_______________________________", align="C")
    pdf.texto(f"CONTRATADA: {contract.contratada.nome}", align="C")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))
    return output_path
