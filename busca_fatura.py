from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from dotenv import load_dotenv
import sys
from datetime import date
from utilities.logsetup import logging
import ctypes
import time
import os

def load_env():
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    dotenv_path = os.path.join(base_path, ".env")
    load_dotenv(dotenv_path)


    
def init():
    service = Service(ChromeDriverManager().install())
    caminho_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    caminho_boleto = os.path.join(caminho_desktop, "Boletos")

    os.makedirs(caminho_boleto, exist_ok=True)

    data_atual = date.today().strftime('%d-%m-%Y')

    options = webdriver.ChromeOptions()
    options.add_argument("--disable-gpu") 
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option("prefs", {
        "download.default_directory": caminho_boleto,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True
    })

    nav = webdriver.Chrome(service=service, options=options)

    return service, options, nav, caminho_desktop, caminho_boleto, data_atual


def get_credentials():
    load_env()
    user_list = [os.getenv(f"US{i}") for i in range(3)]
    password_list = [os.getenv(f"PS{j}") for j in range(3)]
    
    return user_list, password_list

def focus_terminal():
    hwnd = ctypes.windll.kernel32.GetConsoleWindow()
    
    if hwnd:
        ctypes.windll.user32.ShowWindow(hwnd, 5)
        ctypes.windll.user32.SetForegroundWindow(hwnd)

def switch_to_frame():
    WebDriverWait(nav, 20).until(EC.frame_to_be_available_and_switch_to_it((By.ID, "iframeParceiroExternoMarca")))
    logging.info("Switch para iframe de fatura realizado")

def success_ending():
    focus_terminal()
    logging.info("Fatura sendo baixada com sucesso")
    print("Fatura está sendo baixada! \nAguarde até o fim do download da fatura!\n")
    print("\nA fatura se encontra na pasta Boletos na Área de Trabalho.")
    print("Encerrando o programa em 10 segundos: \n")

    for i in range(10, 0, -1):
        print(i)
        time.sleep(1)

    nav.quit()

def error_ending():
    focus_terminal()
    time.sleep(0.5)
    logging.error("Erro fatal durante o download da fatura")
    print("Ocorreu um erro no Download da fatura!")
    print("Encerrando o programa em 5 segundos: \n")

    for i in range(5, 0, -1):
        print(i)

    nav.quit()

def busca_vivo(usuario, senha, opcao_unidade):
    logging.info("busca_vivo iniciado para a unidade: %s", opcao_unidade)
    nav.maximize_window()
    nav.get("https://login.vivo.com.br/loginmarca/appmanager/marca/publico?acesso=empresas&_ga=1.215903191.1168325316.1480354519&documento=10715889000147&app=legacy")

    WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '/html/body/div[5]/div/div[2]/div[1]/div[3]/a[1]')))
    nav.find_element(By.XPATH, '/html/body/div[5]/div/div[2]/div[1]/div[3]/a[1]').click()

    #Procura o Estado de SP em uma Droplist.
    estado_xpath = '/html/body/div[5]/div/div[2]/div[1]/div[4]/div/div[2]/ul/li[25]/a'
    WebDriverWait(nav, 20).until(EC.presence_of_element_located((By.XPATH, estado_xpath)))
    estado_sp = nav.find_element(By.XPATH, estado_xpath)
    nav.execute_script("arguments[0].scrollIntoView();", estado_sp)
    estado_sp.click()
    logging.info("Estado selecionado")

    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '/html/body/div[5]/div/div[2]/div[1]/div[6]/a[1]')))
        nav.find_element(By.XPATH, '/html/body/div[5]/div/div[2]/div[1]/div[6]/a[1]').click()
    
    except Exception as e:
        logging.error("Impossível dar click no botão de login: %s", e)

    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="cpf_cnpj"]')))
        nav.find_element(By.XPATH, '//*[@id="cpf_cnpj"]').click()
        logging.info("Sucesso ao clickar no campo CNPJ do login")
    
    except Exception as e:
        logging.error("Erro ao clicar no campo de CNPJ do login: %s", e)
        error_ending()
        
        return

    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="cpf_cnpj"]')))
        nav.find_element(By.XPATH, '//*[@id="cpf_cnpj"]').send_keys(usuario)
        logging.info("Sucesso ao digitar o username")
    
    except Exception as e:
        logging.error("Erro ao digitar o username: %s", e)
        error_ending()
        return

    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="loginPJ_cpfcnpj_button"]/p')))
        nav.find_element(By.XPATH, '//*[@id="loginPJ_cpfcnpj_button"]/p').click()
        logging.info("Sucesso ao click no botão de avançar após o CPF/CNPJ")
    
    except Exception as e:
        logging.error("Erro ao dar click no botão de avançar após o CPF/CNPJ: %s", e)
        error_ending()
        return

    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="senha_fixo"]')))
        nav.find_element(By.XPATH, '//*[@id="senha_fixo"]').send_keys(senha)
        logging.info("Sucesso ao digitar a senha.")
    
    except Exception as e:
        logging.error("Erro ao digitar a senha: %s", e)
        error_ending()
        return

    try:
        nav.find_element(By.CSS_SELECTOR, '#loginFixo > p').click()
        logging.info("Sucesso ao dar click no botão de login")
    
    except Exception as e:
        focus_terminal()
        logging.error("[ERRO] Algo mudou!: %s", e)
        logging.info("\nEncerrando o programa em 10 segundos: \n")
        
        for i in range(10, 0, -1):
            print(i)
        nav.quit()
        
        return

    def verifica_fatura():
        WebDriverWait(nav, 20).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#boxComFatura > div > h4")))
        status_fatura = nav.find_element(By.CSS_SELECTOR, '#boxComFatura > div > h4')
        
        if "foi paga" in status_fatura.text:
            print("A fatura desse mês não está disponível ou já foi paga.\nAguarde mais um pouco!")
            return True
        
        else:
            return False

    if opcao_unidade == 1:
        switch_to_frame()
        fatura_paga = verifica_fatura()
        
        if fatura_paga:
            error_ending()
            return

    elif opcao_unidade == 2:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.combo_cnpj .btn_cnpj')))
        nav.find_element(By.CSS_SELECTOR, ".combo_cnpj .btn_cnpj").click()
        nav.find_element(By.XPATH, '//*[@id="formSelectedItem"]/ul/li[3]/a/span[2]').click()
        switch_to_frame()
        fatura_paga = verifica_fatura()
       
        if fatura_paga:
            error_ending()
            return

    elif opcao_unidade == 3:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.combo_cnpj .btn_cnpj')))
        nav.find_element(By.CSS_SELECTOR, ".combo_cnpj .btn_cnpj").click()
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="formSelectedItem"]/ul/li[1]/a/span[2]')))
        nav.find_element(By.XPATH, '//*[@id="formSelectedItem"]/ul/li[1]/a/span[2]').click()
        switch_to_frame()
        fatura_paga = verifica_fatura()
        
        if fatura_paga:
            error_ending()
            return

    elif opcao_unidade == 4:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.combo_cnpj .btn_cnpj')))
        nav.find_element(By.CSS_SELECTOR, ".combo_cnpj .btn_cnpj").click()
        
        try:
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//span[@class="second_item" and @data-value="0014-22"]')))
            nav.find_element(By.XPATH, '//span[@class="second_item" and @data-value="0014-22"]').click()
        
        except:
            print("\nNão pude clickar no CNPJ, tentando outra abordagem...")
            time.sleep(0.5)
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="formSelectedItem"]/ul/li[4]/a/span[2]')))
            nav.find_element(By.XPATH, '//*[@id="formSelectedItem"]/ul/li[4]/a/span[2]').click()

        switch_to_frame()
        fatura_paga = verifica_fatura()

    elif opcao_unidade == 5:
        switch_to_frame()
        fatura_paga = verifica_fatura()
        
        if fatura_paga:
            error_ending()
            return

    elif opcao_unidade == 6:
        try:
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.combo_cnpj .btn_cnpj')))
            nav.find_element(By.CSS_SELECTOR, ".combo_cnpj .btn_cnpj").click()
            logging.info("Click no Botão CNPJ para selecionar a unidade efetuado com sucesso.")
        
        except Exception as e:
            logging.error("Impossível efetuar click no botão CNPJ: %s", e)
        
        try:
            logging.info("Tentativa de click no CNPJ da AFASCOM por XPATH.")
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.XPATH,'//*[@id="formSelectedItem"]/ul/li[1]/a/span[2]')))
            nav.find_element(By.XPATH,'//*[@id="formSelectedItem"]/ul/li[1]/a/span[2]').click()
            logging.info("Click no CNPJ da AFASCOM por XPATH bem sucedido na 1° tentativa.")
        
        except:
            logging.error("Não foi possível dar um click no CNPJ da AFASCOM.")
            nav.quit()
        
        try:
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.combo_family button .combo_value')))
            nav.find_element(By.CSS_SELECTOR,".combo_family button .combo_value").click()
            logging.info("Seleção do Combo Box do endereço bem-sucedida.")
        
        except Exception as e:
            logging.error("Falha ao dar um click no Combo Box do endereço: %s", e)
        
        try:
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.first_item[data-value="JAGUARA,BR 140"]')))
            nav.find_element(By.CSS_SELECTOR, '.first_item[data-value="JAGUARA,BR 140"]').click()
            logging.info("Seleção do endereço bem-sucedido.")
            
            switch_to_frame()
            fatura_paga = verifica_fatura()
        
            if fatura_paga:
                error_ending()
                return

            
        except Exception as e:
            logging.error("Falha ao dar um click no endereço: %s", e)


    try:
        WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.ID, 'botaoSegundaVia')))
        nav.find_element(By.ID, 'botaoSegundaVia').click()
        logging.info("Tentativa 01 - Click no botão da segunda via bem-sucedido.")
    
    except Exception:
        logging.error("Falha ao dar click no botão da segunda via.")
        time.sleep(0.5)
        logging.info("Tentando novamente.")
        
        try:
            WebDriverWait(nav, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '#botaoSegundaVia > p')))
            nav.find_element(By.CSS_SELECTOR, '#botaoSegundaVia > p').click()
            logging.info("Tentativa 02 - Click no botão da segunda via bem-sucedido.")
        
        except:
            logging.error("Falha em acionar o download da fatura.")
            time.sleep(0.5)
            error_ending()
            return

    success_ending()

def busca_embratel(usuario, senha, opcao_unidade):
    logging.info("busca_vivo iniciado para a unidade: %s", opcao_unidade)
    nav.maximize_window()
    nav.get("https://webebt01.embratel.com.br/EmbratelOnLine/")
    
    #Logon
    nav.implicitly_wait(10)
    get_credentials()
    nav.find_element(By.CSS_SELECTOR, '#login').send_keys(usuario)
    nav.find_element(By.CSS_SELECTOR, '#password').send_keys(senha)
    nav.find_element(By.CSS_SELECTOR, '#Button1').click()

    if "AlteraSenha" in nav.current_url:
        focus_terminal()
        print("""Alteração de senha detectada.\nImpossível continuar, contate o Guilherme.""")
        nav.quit()        
        
    nav.find_element(By.LINK_TEXT, "Fatura On Line").click()
    nav.find_element(By.XPATH, '/html/body/table[2]/tbody/tr/td[2]\
        /table/tbody/tr[4]/td/form[1]/table[3]/tbody/tr/td[2]/select/option[2]').click()
    nav.find_element(By.CSS_SELECTOR, '#onetrust-accept-btn-handler').click()
    nav.find_element(By.XPATH, '//*[@id="submit"]').click()
    nav.find_element(By.XPATH, '/html/body/table[3]/tbody/tr[5]/td[2]/table/tbody/tr/td[1]/input').click() #Botão de selecionar fatura
    nav.find_element(By.XPATH, '/html/body/table[2]/tbody/tr/td[3]/div/table/tbody/tr[5]/td[3]').click() #Click em Boleto bancário   
    
    time.sleep(1)
    print("\nAguarde até o fim do download da fatura!\n")
    print("Encerrando o programa em 5 segundos: \n")
    
    for i in range(10, 0, -1):
        print(i)
        time.sleep(1)
    
    nav.quit()


while True:
    print("\n")
    opcao_unidade = int(input("""Selecione qual boleto deseja baixar:\n
        1: VIVO - CRISTO REI.           -     VENC: 20
        2: VIVO - BETANIA FRANCISCANA   -     VENC: 20
        3: VIVO - SESF                  -     VENC: 20
        4: VIVO - AFASJO - CECOM        -     VENC: 12
        5: VIVO - AFASJO - CEIMA        -     VENC: 02
        6: VIVO - AFASCOM               -     VENC: 02
        7: EMBRATEL - AFASCOM           -     VENC: 10
        0: SAIR
    """))

    if opcao_unidade not in [1, 2, 3, 4, 5, 6, 7, 0]:
        print("opção inválida!")

    if opcao_unidade == 0:
        print("Encerrando o programa!")
        break
    
    else:
        print('Inicializando o download da fatura!')

    match opcao_unidade:
        case 1:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[0], password_list[0], opcao_unidade)
        
        case 2:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[0], password_list[0], opcao_unidade)
        
        case 3:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[0], password_list[0], opcao_unidade)
        
        case 4:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[1], password_list[1], opcao_unidade)
        
        case 5:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[1], password_list[1], opcao_unidade)
        

        case 6:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_vivo(user_list[0], password_list[0], opcao_unidade)

        case 7:
            service, options, nav, caminho_desktop, caminho_boleto, data_atual = init()
            user_list, password_list = get_credentials()
            busca_embratel(user_list[2], password_list[2], opcao_unidade)
