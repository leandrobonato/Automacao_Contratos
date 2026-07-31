# Automação de Contratos 📄✍️

Sistema em Python que automatiza todo o ciclo de vida operacional de um contrato: **preenchimento do documento Word, geração da versão final em PDF e envio para assinatura digital**, eliminando o trabalho manual de copiar e colar dados em templates e organizar o envio para os signatários.

## O problema que resolve

Empresas que fecham contratos com frequência (prestação de serviço, NDA, termos de parceria) costumam repetir o mesmo processo manual: abrir o Word, editar campos um a um, exportar em PDF, anexar em um e-mail ou plataforma de assinatura. É lento e sujeito a erro humano (nome trocado, cláusula desatualizada, campo esquecido).

Este projeto resolve isso com um pipeline de 3 passos, disparado por um único comando, a partir de um arquivo de dados (JSON):

```
dados do contrato (JSON) → template Word preenchido → PDF final → link de assinatura digital
```

## Como funciona

1. **Preenchimento do template** — os dados do contrato (partes, objeto, valor, prazo, foro) são injetados em um template `.docx` usando `python-docx`, preservando a formatação original do documento.
2. **Geração do PDF final** — a versão definitiva do contrato é montada em PDF com `fpdf2`, pronta para envio e assinatura.
3. **Envio para assinatura digital** — o PDF é enviado via `requests` para a API de um provedor de assinatura eletrônica (Autentique, Clicksign, D4Sign, DocuSign, etc.), com os signatários e seus e-mails.

O sistema roda em **modo mock** por padrão (`MOCK_SIGNATURE_API=true`), simulando o envio sem exigir credenciais reais — ideal para demonstração e testes. Basta configurar a URL e o token de um provedor real para operar em produção.

## Stack técnica

| Etapa                     | Biblioteca      |
|---------------------------|-----------------|
| Preenchimento de Word     | `python-docx`   |
| Geração de PDF            | `fpdf2`         |
| Integração com API de assinatura | `requests` |
| Configuração              | `python-dotenv` |
| Testes                    | `pytest`        |

## Estrutura do projeto

```
Automacao_Contratos/
├── app/
│   ├── config.py                 # Configurações via .env
│   ├── models.py                 # Estruturas de dados do contrato
│   ├── build_default_template.py # Gera o template Word padrão
│   ├── template_filler.py        # Preenchimento do .docx (python-docx)
│   ├── pdf_generator.py          # Geração do PDF final (fpdf2)
│   ├── signature_service.py      # Envio para assinatura digital (requests)
│   └── main.py                   # Orquestrador / CLI
├── templates/                    # Templates .docx com placeholders {{campo}}
├── data/                         # Dados de exemplo dos contratos (JSON)
├── output/                       # Arquivos gerados (.docx e .pdf)
├── tests/                        # Testes automatizados (pytest)
├── DOCUMENTATION.md              # Documentação técnica detalhada
└── requirements.txt
```

## Como executar

```bash
# 1. Crie e ative um ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/Mac

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure o ambiente
copy .env.example .env

# 4. Gere o template Word padrão (uma única vez)
python -m app.build_default_template

# 5. Rode o pipeline completo com os dados de exemplo
python -m app.main --dados data/exemplo_contrato.json
```

Os arquivos `contrato_<id>.docx` e `contrato_<id>.pdf` serão gerados em `output/`.

Para gerar sem enviar para assinatura:

```bash
python -m app.main --dados data/exemplo_contrato.json --sem-assinatura
```

## Testes

```bash
pytest -q
```

## Próximos passos possíveis

- Suporte a múltiplos templates de contrato (NDA, locação, prestação de serviço) selecionáveis por parâmetro.
- Webhook para receber a confirmação de assinatura e atualizar o status do contrato.
- Interface web simples (Flask/FastAPI) para upload dos dados em vez de JSON manual.

---

Projeto desenvolvido como demonstração de automação de processos documentais em Python. Consulte [DOCUMENTATION.md](DOCUMENTATION.md) para detalhes técnicos de cada módulo.
