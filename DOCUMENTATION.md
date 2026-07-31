# Documentação Técnica — Automação de Contratos

## Visão geral da arquitetura

O sistema é dividido em módulos com responsabilidade única, orquestrados por `app/main.py`:

```
JSON de dados ──► ContractData ──► fill_template() ──► contrato_<id>.docx
                              │
                              └──► generate_pdf() ──► contrato_<id>.pdf ──► SignatureClient.send_for_signature()
```

## Módulos

### `app/config.py`

Carrega variáveis de ambiente do arquivo `.env` (via `python-dotenv`) e expõe um objeto `settings` com:

- `templates_dir`, `data_dir`, `output_dir` — caminhos usados pelo pipeline.
- `signature_api_url`, `signature_api_token` — credenciais do provedor de assinatura digital.
- `mock_signature_api` — quando `true`, nenhuma chamada de rede real é feita.

### `app/models.py`

Define as estruturas de dados do contrato com `dataclasses`:

- `Parte` — nome, documento (CPF/CNPJ), endereço e e-mail de uma das partes.
- `Signatario` — nome, e-mail e papel (contratante, contratada, testemunha) de quem assinará digitalmente.
- `ContractData` — dados completos do contrato. O método `to_context()` achata os campos em um dicionário `{placeholder: valor}` usado para preencher o template Word; `from_dict()` constrói o objeto a partir do JSON de entrada.

### `app/build_default_template.py`

Gera um template `.docx` padrão de contrato de prestação de serviços, com placeholders no formato `{{campo}}` (ex.: `{{contratante_nome}}`, `{{valor}}`). Executar com:

```bash
python -m app.build_default_template
```

Isso cria `templates/contrato_prestacao_servico.docx`. Não é necessário reexecutar caso o usuário forneça seu próprio template — desde que use os mesmos nomes de placeholder (ver seção "Placeholders suportados").

### `app/template_filler.py`

Função `fill_template(template_path, output_path, context)`:

- Abre o `.docx` com `python-docx`.
- Substitui `{{chave}}` pelo valor correspondente em `context`, percorrendo parágrafos e tabelas.
- Trata o caso em que o Word divide um mesmo placeholder em múltiplos `runs` (comum após edições manuais no template): concatena o texto de todos os runs do parágrafo antes de aplicar a substituição, e limpa os runs excedentes.
- Salva o resultado em `output_path`.

### `app/pdf_generator.py`

Função `generate_pdf(contract: ContractData, output_path)`:

- Usa uma subclasse de `FPDF` (`ContractPDF`) com cabeçalho e rodapé customizados (numeração de página).
- Monta o PDF final diretamente a partir do objeto `ContractData` — não depende de um conversor externo docx→pdf (LibreOffice/MS Word), portanto funciona em qualquer SO com apenas `fpdf2` instalado.
- Usa o método auxiliar `texto()` (wrapper de `multi_cell`) que sempre reposiciona o cursor na margem esquerda ao final de cada bloco (`new_x="LMARGIN", new_y="NEXT"). Isso é necessário porque, no fpdf2 ≥ 2.7, `multi_cell` não retorna automaticamente para a margem esquerda — sem isso, chamadas subsequentes de texto ficam "coladas" na margem direita e o PDF falha ao renderizar.
- Fontes core (`Helvetica`) em codificação latin-1 já cobrem acentuação do português (á, é, í, ó, ú, ã, õ, ç, ê, â).

### `app/signature_service.py`

Classe `SignatureClient`:

- `send_for_signature(pdf_path, signatarios, contrato_id)` envia o PDF via `requests.post` (multipart) para `SIGNATURE_API_URL`, autenticado com Bearer token (`SIGNATURE_API_TOKEN`).
- O payload (arquivo + metadados dos signatários) é um formato **genérico de exemplo**. Cada provedor real (Autentique, Clicksign, D4Sign, DocuSign, Adobe Sign...) tem seu próprio contrato de API — ajuste o corpo da requisição e o parsing da resposta em `send_for_signature` conforme a documentação do provedor escolhido.
- Modo mock (`MOCK_SIGNATURE_API=true`, padrão): não faz nenhuma chamada de rede, apenas retorna um resultado simulado (`SignatureRequestResult`). Use para demonstrações e testes automatizados sem credenciais reais.
- Erros de rede/API são convertidos em `SignatureAPIError`.

### `app/main.py`

CLI (`argparse`) que orquestra o pipeline:

```bash
python -m app.main --dados data/exemplo_contrato.json [--template caminho.docx] [--sem-assinatura]
```

- `--dados`: JSON com os dados do contrato (ver formato abaixo).
- `--template`: template `.docx` a usar (padrão: `templates/contrato_prestacao_servico.docx`).
- `--sem-assinatura`: gera os arquivos mas não envia para assinatura digital.

## Formato do JSON de entrada

```json
{
  "contrato_id": "2026-0001",
  "objeto": "descrição do serviço prestado",
  "valor": "R$ 12.000,00",
  "forma_pagamento": "descrição da forma de pagamento",
  "prazo": "6 meses",
  "cidade": "São Paulo/SP",
  "data_assinatura": "15 de julho de 2026",
  "foro": "São Paulo/SP",
  "contratante": {"nome": "...", "documento": "...", "endereco": "...", "email": "..."},
  "contratada":  {"nome": "...", "documento": "...", "endereco": "...", "email": "..."},
  "signatarios": [
    {"nome": "...", "email": "...", "papel": "contratante"},
    {"nome": "...", "email": "...", "papel": "contratada"}
  ]
}
```

## Placeholders suportados no template Word

`{{contrato_id}}`, `{{objeto}}`, `{{valor}}`, `{{forma_pagamento}}`, `{{prazo}}`, `{{cidade}}`, `{{data_assinatura}}`, `{{foro}}`, `{{contratante_nome}}`, `{{contratante_documento}}`, `{{contratante_endereco}}`, `{{contratante_email}}`, `{{contratada_nome}}`, `{{contratada_documento}}`, `{{contratada_endereco}}`, `{{contratada_email}}`.

## Variáveis de ambiente (`.env`)

| Variável                | Descrição                                                          | Padrão      |
|--------------------------|---------------------------------------------------------------------|-------------|
| `SIGNATURE_API_URL`      | URL da API do provedor de assinatura digital                        | (vazio)     |
| `SIGNATURE_API_TOKEN`    | Token/API key do provedor                                            | (vazio)     |
| `MOCK_SIGNATURE_API`     | `true`/`false` — simula o envio sem chamada de rede real             | `true`      |
| `OUTPUT_DIR`             | Pasta onde os arquivos gerados (.docx/.pdf) são salvos               | `output`    |

## Testes

`tests/test_pipeline.py` cobre os três estágios do pipeline:

- Preenchimento do template (garante que nenhum placeholder `{{...}}` restou no documento final).
- Geração do PDF (garante que o arquivo é criado e não está vazio).
- Envio mockado para assinatura (garante o retorno esperado do `SignatureClient`).

```bash
pytest -q
```

## Adaptando para um provedor de assinatura real

1. Crie uma conta no provedor escolhido e obtenha a API key.
2. Preencha `SIGNATURE_API_URL` e `SIGNATURE_API_TOKEN` no `.env` e defina `MOCK_SIGNATURE_API=false`.
3. Ajuste o corpo da requisição em `SignatureClient.send_for_signature` (`app/signature_service.py`) para o formato exigido pela API do provedor (a maioria trabalha com upload de arquivo + lista de signatários com nome/e-mail/ordem de assinatura).
4. Ajuste o parsing da resposta (`payload.get(...)`) conforme os campos retornados pela API real.
