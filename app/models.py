"""Estruturas de dados usadas para preencher os contratos."""
from dataclasses import dataclass, field
from typing import List


@dataclass
class Parte:
    nome: str
    documento: str  # CPF ou CNPJ
    endereco: str
    email: str


@dataclass
class Signatario:
    nome: str
    email: str
    papel: str = "signatario"  # ex: contratante, contratada, testemunha


@dataclass
class ContractData:
    contrato_id: str
    objeto: str
    valor: str
    forma_pagamento: str
    prazo: str
    cidade: str
    data_assinatura: str
    foro: str
    contratante: Parte
    contratada: Parte
    signatarios: List[Signatario] = field(default_factory=list)

    def to_context(self) -> dict:
        """Achata os dados em um dicionário de placeholders para o template Word."""
        return {
            "contrato_id": self.contrato_id,
            "objeto": self.objeto,
            "valor": self.valor,
            "forma_pagamento": self.forma_pagamento,
            "prazo": self.prazo,
            "cidade": self.cidade,
            "data_assinatura": self.data_assinatura,
            "foro": self.foro,
            "contratante_nome": self.contratante.nome,
            "contratante_documento": self.contratante.documento,
            "contratante_endereco": self.contratante.endereco,
            "contratante_email": self.contratante.email,
            "contratada_nome": self.contratada.nome,
            "contratada_documento": self.contratada.documento,
            "contratada_endereco": self.contratada.endereco,
            "contratada_email": self.contratada.email,
        }

    @staticmethod
    def from_dict(data: dict) -> "ContractData":
        return ContractData(
            contrato_id=data["contrato_id"],
            objeto=data["objeto"],
            valor=data["valor"],
            forma_pagamento=data["forma_pagamento"],
            prazo=data["prazo"],
            cidade=data["cidade"],
            data_assinatura=data["data_assinatura"],
            foro=data["foro"],
            contratante=Parte(**data["contratante"]),
            contratada=Parte(**data["contratada"]),
            signatarios=[Signatario(**s) for s in data.get("signatarios", [])],
        )
