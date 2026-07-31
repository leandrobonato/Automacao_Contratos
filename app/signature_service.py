"""Envio do PDF final para um provedor de assinatura digital via API REST.

Implementado com a biblioteca `requests`. O provedor real (Autentique,
Clicksign, D4Sign, DocuSign etc.) pode ser plugado configurando
SIGNATURE_API_URL e SIGNATURE_API_TOKEN no .env — o formato de payload aqui é
um exemplo genérico (multipart: arquivo + metadados dos signatários) e deve
ser ajustado ao contrato da API escolhida.

MOCK_SIGNATURE_API=true evita chamadas de rede reais, permitindo demonstrar o
fluxo completo sem uma conta/credencial de produção.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import List

import requests

from app.config import settings
from app.models import Signatario


@dataclass
class SignatureRequestResult:
    sucesso: bool
    documento_id: str
    status: str
    mensagem: str


class SignatureAPIError(RuntimeError):
    """Erro ao comunicar com a API de assinatura digital."""


class SignatureClient:
    def __init__(self, api_url: str = None, api_token: str = None, mock: bool = None):
        self.api_url = api_url or settings.signature_api_url
        self.api_token = api_token or settings.signature_api_token
        self.mock = settings.mock_signature_api if mock is None else mock

    def send_for_signature(
        self, pdf_path: Path, signatarios: List[Signatario], contrato_id: str
    ) -> SignatureRequestResult:
        """Envia o PDF para assinatura digital e retorna o resultado da solicitação."""
        if self.mock:
            return SignatureRequestResult(
                sucesso=True,
                documento_id=f"MOCK-{contrato_id}",
                status="aguardando_assinatura",
                mensagem=(
                    f"[MOCK] Documento '{pdf_path.name}' enviado para "
                    f"{len(signatarios)} signatário(s). Nenhuma chamada real foi feita."
                ),
            )

        if not self.api_url or not self.api_token:
            raise SignatureAPIError(
                "SIGNATURE_API_URL e SIGNATURE_API_TOKEN precisam estar configurados "
                "no .env quando MOCK_SIGNATURE_API=false."
            )

        headers = {"Authorization": f"Bearer {self.api_token}"}
        metadata = {
            "contrato_id": contrato_id,
            "signatarios": [
                {"nome": s.nome, "email": s.email, "papel": s.papel} for s in signatarios
            ],
        }

        with open(pdf_path, "rb") as arquivo:
            files = {"file": (pdf_path.name, arquivo, "application/pdf")}
            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    files=files,
                    data={"metadata": str(metadata)},
                    timeout=30,
                )
                response.raise_for_status()
            except requests.RequestException as exc:
                raise SignatureAPIError(f"Falha ao enviar contrato para assinatura: {exc}") from exc

        payload = response.json() if response.content else {}
        return SignatureRequestResult(
            sucesso=True,
            documento_id=payload.get("id", ""),
            status=payload.get("status", "enviado"),
            mensagem="Documento enviado com sucesso para assinatura digital.",
        )
