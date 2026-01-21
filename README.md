# Automação de IPTU - SEFIN Belém

Bot desenvolvido em Python para automatizar a emissão da 2ª via do IPTU de Belém/PA. O sistema realiza a leitura de captchas, preenche dados automaticamente e realiza o download da guia consolidada.

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![Selenium](https://img.shields.io/badge/Selenium-WebDriver-43B02A?style=for-the-badge&logo=selenium)
![Flask](https://img.shields.io/badge/Flask-Web_Interface-000000?style=for-the-badge&logo=flask)

## Funcionalidades

- **Bypass de Captcha:** Leitura automática do código de verificação diretamente do HTML (exploração de falha de segurança no front-end).
- **Persistência de Dados:** Injeção de scripts JavaScript e disparos de eventos (`dispatchEvent`) para impedir que o site limpe os campos automaticamente durante a navegação.
- **Seleção em Lote:** Marcação automática de todas as parcelas/débitos disponíveis via manipulação de DOM.
- **Download Gerenciado:** Configuração de preferências do Chrome Driver para baixar e renomear o PDF automaticamente no diretório do projeto.
- **Interface Web:** Front-end em HTML/CSS para inserção da inscrição imobiliária.

## Tecnologias Utilizadas

- **Backend:** Python 3
- **Automação:** Selenium WebDriver
- **Interface:** Flask (Renderização de Templates)
- **Frontend:** HTML5, CSS3

## Pré-requisitos

- Python 3 instalado
- Google Chrome instalado

## Como Rodar o Projeto

1. Clone o repositório:
   ```bash
   git clone [https://github.com/thiaarjo/Automacao_IPTU.git](https://github.com/thiaarjo/Automacao_IPTU.git)
   cd Automacao_IPTU