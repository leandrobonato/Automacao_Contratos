"""Orquestra o fluxo completo de automação de contratos:

1. Preenche o template Word com os dados do contrato
2. Gera a versão final em PDF
3. Envia o PDF para assinatura digital

Uso:
    python -m app.main --dados data/exemplo_contrato.json
"""
import argparse
import json
import sys
from pathlib import Path

from app.config import settings
from app.models import ContractData
from app.pdf_generator import generate_pdf
from app.signature_service import SignatureAPIError, SignatureClient
from app.template_filler import fill_template


def carregar_contrato(caminho_json: Path) -> ContractData:
    with open(caminho_json, "r", encoding="utf-8") as f:
        dados = json.load(f)
    return ContractData.from_dict(dados)


def processar_contrato(
    contrato: ContractData,
    template_path: Path,
    enviar_assinatura: bool = True,
) -> dict:
    docx_saida = settings.output_dir / f"contrato_{contrato.contrato_id}.docx"
    pdf_saida = settings.output_dir / f"contrato_{contrato.contrato_id}.pdf"

    print(f"[1/3] Preenchendo template Word -> {docx_saida.name}")
    fill_template(template_path, docx_saida, contrato.to_context())

    print(f"[2/3] Gerando PDF final -> {pdf_saida.name}")
    generate_pdf(contrato, pdf_saida)

    resultado_assinatura = None
    if enviar_assinatura:
        print("[3/3] Enviando para assinatura digital...")
        cliente = SignatureClient()
        resultado_assinatura = cliente.send_for_signature(
            pdf_saida, contrato.signatarios, contrato.contrato_id
        )
        print(f"      Status: {resultado_assinatura.status} | {resultado_assinatura.mensagem}")
    else:
        print("[3/3] Envio para assinatura digital pulado (--sem-assinatura).")

    return {
        "docx": str(docx_saida),
        "pdf": str(pdf_saida),
        "assinatura": resultado_assinatura,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Automação de contratos: Word -> PDF -> Assinatura digital")
    parser.add_argument(
        "--dados",
        type=Path,
        default=settings.data_dir / "exemplo_contrato.json",
        help="Caminho do arquivo JSON com os dados do contrato",
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=settings.templates_dir / "contrato_prestacao_servico.docx",
        help="Caminho do template .docx a ser preenchido",
    )
    parser.add_argument(
        "--sem-assinatura",
        action="store_true",
        help="Não envia o contrato para assinatura digital, apenas gera os arquivos",
    )
    args = parser.parse_args()

    if not args.template.exists():
        print(
            f"Template não encontrado em {args.template}.\n"
            "Gere o template padrão com: python -m app.build_default_template",
            file=sys.stderr,
        )
        sys.exit(1)

    contrato = carregar_contrato(args.dados)

    try:
        resultado = processar_contrato(contrato, args.template, enviar_assinatura=not args.sem_assinatura)
    except SignatureAPIError as exc:
        print(f"Erro no envio para assinatura: {exc}", file=sys.stderr)
        sys.exit(2)

    print("\nProcesso concluído com sucesso.")
    print(f"  Word: {resultado['docx']}")
    print(f"  PDF:  {resultado['pdf']}")


if __name__ == "__main__":
    main()
