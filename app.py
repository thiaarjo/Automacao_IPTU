import os
import glob
import time
from flask import Flask, render_template, request
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from webdriver_manager.chrome import ChromeDriverManager

app = Flask(__name__)

# Rota para a pagina inicial
@app.route('/')
def home():
    return render_template('index.html')

# Rota para processamento da automacao
@app.route('/processar', methods=['POST'])
def processar():
    raw_inscricao = request.form['inscricao']
    # Remove caracteres nao numericos da inscricao
    inscricao_apenas_numeros = "".join(filter(str.isdigit, raw_inscricao))
    
    print(f"[INFO] Recebido: {raw_inscricao}")
    print(f"[INFO] Processando inscricao: {inscricao_apenas_numeros}")
    
    resultado = executar_automacao_iptu(inscricao_apenas_numeros)
    
    return f"""
    <div style="font-family: sans-serif; text-align: center; padding: 50px;">
        <h1>Automacao Concluida</h1>
        <p>{resultado}</p>
        <br>
        <a href='/' style="padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 5px;">Voltar</a>
    </div>
    """

def executar_automacao_iptu(inscricao_limpa):
    driver = None
    try:
        # Configuracao de diretorio e preferencias de download
        pasta_atual = os.getcwd()
        arquivo_final = "Boleto_IPTU.pdf"
        caminho_final = os.path.join(pasta_atual, arquivo_final)
        
        # Remove arquivo anterior se existir para evitar conflitos
        if os.path.exists(caminho_final):
            os.remove(caminho_final)
            print("[INFO] Arquivo anterior removido.")

        # Configuracao das opcoes do Chrome
        profile = {
            "download.default_directory": pasta_atual,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }
        
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_experimental_option("prefs", profile)
        
        # Inicializacao do WebDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        print("[INFO] Acessando portal SEFIN Belem...")
        driver.get("https://www.belem.pa.gov.br/sefin/rotinas/2ViaExercicio/principalexercicio.php")
        
        # 1. Selecao do tipo de imposto (IPTU - Valor 41)
        elemento_select = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "tipoImposto"))
        )
        select = Select(elemento_select)
        select.select_by_value("41") 
        time.sleep(2) 

        # 2. Preenchimento da Inscricao com persistencia de dados
        # Utiliza injecao JS e manipulacao de eventos para evitar limpeza automatica do campo
        campo_inscricao = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "numInscricao"))
        )
        
        try:
            campo_inscricao.click()
        except:
            pass
        
        # Primeira injecao
        driver.execute_script("arguments[0].value = arguments[1];", campo_inscricao, inscricao_limpa)
        
        # Dispara evento de clique no captcha para forcar validacao do site
        driver.find_element(By.ID, "resultadoCalculo").click()
        time.sleep(1)
        
        # Re-injecao do valor e disparo de eventos de mudanca
        driver.execute_script("arguments[0].value = arguments[1];", campo_inscricao, inscricao_limpa)
        driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", campo_inscricao)
        
        # Foco final no campo do captcha
        driver.find_element(By.ID, "resultadoCalculo").click()
        
        # 3. Bypass do Captcha
        # Leitura direta do codigo de verificacao presente no HTML (span#textoCalculo)
        print("[INFO] Extraindo codigo do captcha...")
        elemento_segredo = driver.find_element(By.ID, "textoCalculo")
        codigo_quebrado = elemento_segredo.get_attribute("innerText").strip()
        
        driver.find_element(By.ID, "resultadoCalculo").send_keys(codigo_quebrado)
        print(f"[INFO] Captcha preenchido: {codigo_quebrado}")
        
        # Executa a pesquisa
        driver.find_element(By.ID, "pesquisar").click()

        # 4. Confirmacao dos dados do contribuinte
        print("[INFO] Aguardando confirmacao de dados...")
        botao_sim = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "dadosOK"))
        )
        time.sleep(1)
        botao_sim.click()

        # 5. Selecao de debitos
        print("[INFO] Selecionando todas as parcelas...")
        checkbox_todos = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "selecTudo"))
        )
        time.sleep(1)
        checkbox_todos.click()

        # 6. Download da Guia
        print("[INFO] Iniciando download da guia...")
        botao_imprimir = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "imprimir"))
        )
        botao_imprimir.click()
        
        # Monitoramento do download e renomeacao do arquivo
        download_sucesso = False
        tempo_limite = 30
        contador = 0
        
        while contador < tempo_limite:
            # Busca pelo arquivo PDF mais recente na pasta
            arquivos_pdf = glob.glob(os.path.join(pasta_atual, "*.pdf"))
            
            if arquivos_pdf:
                arquivo_mais_recente = max(arquivos_pdf, key=os.path.getctime)
                
                # Verifica se o download foi concluido (.crdownload e temporario)
                if not arquivo_mais_recente.endswith(".crdownload"):
                    print(f"[INFO] Arquivo detectado: {arquivo_mais_recente}")
                    
                    try:
                        os.rename(arquivo_mais_recente, caminho_final)
                        download_sucesso = True
                        break
                    except Exception as e:
                        print(f"[WARN] Tentativa de renomear falhou: {e}")
            
            time.sleep(1)
            contador += 1

        if download_sucesso:
            return f"""
            <b>Processo finalizado com sucesso.</b><br>
            Arquivo salvo em: {caminho_final}<br>
            """
        else:
            return "Erro: O tempo limite para download expirou."

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return f"Erro na execucao: {str(e)}"
    
    finally:
        pass 

if __name__ == '__main__':
    app.run(debug=True, port=5000)