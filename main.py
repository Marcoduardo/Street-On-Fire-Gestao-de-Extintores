import sys, os, requests,  tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from Classes.Classes_Modelos import Base
from Classes.Classes_Extintores import CadastroExtintor, ExtintoresCadastrados
from Classes.Classes_Checklists import RegistroChecklist, ChecklistRegistrados
from Classes.Classes_Responsaveis import ResponsaveisCadastrados, FormularioResponsavel
from Classes.Classes_Notificacoes_Manutencao import Notificacoes
from Classes.Classes_Relatorio_Extintores import RelatoriosExtintorForm
from Classes.Classes_Auxiliares import ContadoresTab, MenuCreator, TelaCarregamento
from PyQt5 import QtWidgets
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QTabWidget, QMainWindow

class ChecklistApp(QMainWindow):
    def __init__(self, session):
        super().__init__()

        self.session = session
        self.tab_dict = {}

        self.setWindowTitle("Street On Fire - Gestão de Extintores")
        self.setGeometry(100, 100, 1100, 900)
        self.setStyleSheet("background-color: #f66370;")
        self.menu_creator = MenuCreator(self, session)
        self.menu_creator.cria_menu()

        # Crie um espaço para a visualização das abas
        self.tabWidget = QTabWidget()
        self.setCentralWidget(self.tabWidget)

        # Crie a aba "Contadores" e adicione-a ao QTabWidget
        contador_tab = ContadoresTab(session, self.tabWidget)  # Passe a referência do QTabWidget
        self.tabWidget.addTab(contador_tab, "Avisos do Sistema")

        # Adicione a chave 'Contadores' ao dicionário self.tab_dict
        self.tab_dict["Avisos do Sistema"] = contador_tab

        self.tabWidget.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #a0c1e5; /* Cor da borda da aba */
                border-radius: 5px; /* Borda arredondada da aba */
                background-color: #f0f0f0; /* Cor de fundo do conteúdo da aba */
            }

            QTabWidget::tab-bar {
                left: 10px; /* Espaçamento esquerdo para melhorar a aparência */
            }

            QTabBar::tab:selected {
                background-color: #a0c1e5; /* Cor de fundo da aba selecionada */
                color: #FFFFFF; /* Cor do título da aba selecionada */
                font-size: 16px; /* Tamanho da fonte da aba selecionada */
                border-top-left-radius: 10px; /* Arredonda a borda esquerda da aba selecionada */
                border-top-right-radius: 10px; /* Arredonda a borda direita da aba selecionada */
            }
 
            QTabBar::tab:!selected {
                background-color: #0078d4; /* Cor de fundo das abas não selecionadas */
                color: #000000; /* Cor do título das abas não selecionadas */
                font-size: 14px; /* Tamanho da fonte das abas não selecionadas */
                border-top-left-radius: 10px; /* Arredonda a borda esquerda da aba selecionada */
                border-top-right-radius: 10px; /* Arredonda a borda direita da aba selecionada */
            }
        """)

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

    # FUNÇÕES DE CHECKLIST -----------------------------------------------------------------------------------------------------

    def baixa_icones(self, icon_url):
        try:
            # Use o módulo tempfile para obter o diretório de arquivos temporários
            temp_folder = os.path.join(tempfile.gettempdir(), "temp_icons")

            # Verifica se o diretório temporário existe, senão, cria
            if not os.path.exists(temp_folder):
                os.makedirs(temp_folder)

            # Obtém o nome do arquivo a partir da URL
            filename = os.path.join(temp_folder, os.path.basename(icon_url))

            # Verifica se o ícone já existe na pasta temporária
            if not os.path.isfile(filename):
                # Tentar fazer o download da imagem usando o requests
                try:
                    response = requests.get(icon_url)
                    if response.status_code == 200:
                        # Salve a imagem em um arquivo temporário
                        with open(filename, "wb") as f:
                            f.write(response.content)
                except requests.exceptions.RequestException as e:
                    print(f"Falha ao baixar o ícone da web: {e}")

            # Crie um ícone a partir do arquivo temporário
            icon = QIcon(filename)
            return icon

        except Exception as e:
            print(f"Erro ao carregar o ícone: {e}")
            return self.carrega_icones_locais(icon_url)
        
    def carrega_icones_locais(self, icon_url):
        # Use o módulo tempfile para obter o diretório de arquivos temporários
        temp_folder = os.path.join(tempfile.gettempdir(), "temp_icons")

        # Obtém o nome do arquivo a partir da URL
        filename = os.path.join(temp_folder, os.path.basename(icon_url))

        # Verifica se o ícone local existe
        if os.path.isfile(filename):
            icon = QIcon(filename)
            return icon
        else:
            print(f"Ícone local não encontrado.")
            return None       
        
    def cria_aba_checklist_registrados(self):
        if "Checklists Registrados" not in self.tab_dict:
            self.aba_checklist = ChecklistRegistrados(self, self.session)
            
            # Define a cor de fundo da aba (substitua #RRGGBB pelo código de cores desejado)
            aba_estilo = "background-color: #ffffff;"
            
            # Aplica o estilo à aba
            self.aba_checklist.setStyleSheet(aba_estilo)
            
            # Adiciona a aba ao QTabWidget
            self.tabWidget.addTab(self.aba_checklist, "Checklists Registrados")
            
            self.tab_dict["Checklists Registrados"] = self.aba_checklist
            
            # Define a aba recém-criada como a aba ativa
            self.tabWidget.setCurrentWidget(self.aba_checklist)

    def form_registro_checklist(self):
        formulario_checklist = RegistroChecklist(self, self.session)
        formulario_checklist.exec_()

    # FUNÇÕES DE EXTINTORES -----------------------------------------------------------------------------------------------------

    def cria_aba_extintores_cadastrados(self):
        if "Extintores Cadastrados" not in self.tab_dict:
            self.aba_extintor = ExtintoresCadastrados(self, self.session)

            # Define a cor de fundo da aba (substitua #RRGGBB pelo código de cores desejado)
            aba_estilo = "background-color: #ffffff;"

            # Aplica o estilo à aba
            self.aba_extintor.setStyleSheet(aba_estilo)

            # Adiciona a aba ao QTabWidget
            self.tabWidget.addTab(self.aba_extintor, "Extintores Cadastrados")

            self.tab_dict["Extintores Cadastrados"] = self.aba_extintor

            # Define a aba recém-criada como a aba ativa
            self.tabWidget.setCurrentWidget(self.aba_extintor)

    def form_cadastro_extintores(self):
        cadastro_extintor = CadastroExtintor(self, self.session)
        cadastro_extintor.exec_()

    # FUNÇÕES DE RELATORIOS DE EXTINTORES -----------------------------------------------------------------------------------------------------

    def form_registro_extintor(self):
        relatorio_extintor = RelatoriosExtintorForm(self, self.session)
        relatorio_extintor.exec_()
        
    # FUNÇÕES DE RESPONSAVEIS -----------------------------------------------------------------------------------------------------

    def cria_aba_responsaveis_cadastrados(self):
        if "Responsaveis Cadastrados" not in self.tab_dict:
            self.aba_responsaveis = ResponsaveisCadastrados(self, self.session)

            # Define a cor de fundo da aba (substitua #RRGGBB pelo código de cores desejado)
            aba_estilo = "background-color: #ffffff;"

            # Aplica o estilo à aba
            self.aba_responsaveis.setStyleSheet(aba_estilo)

            # Adiciona a aba ao QTabWidget
            self.tabWidget.addTab(self.aba_responsaveis, "Responsaveis Cadastrados")

            self.tab_dict["Responsaveis Cadastrados"] = self.aba_responsaveis

            # Define a aba recém-criada como a aba ativa
            self.tabWidget.setCurrentWidget(self.aba_responsaveis)

    def form_cadastro_responsavel(self):
        formulario_responsavel = FormularioResponsavel(self, self.session)
        formulario_responsavel.exec_()

    # FUNÇÕES DE NOTIFICAÇÕES -----------------------------------------------------------------------------------------------------

    def form_notificacoes(self):
        notificacoes = Notificacoes(self, self.session)
        notificacoes.exec_()

    # FIM DAS FUNCOES DA CLASSE PRINCIPAL -------------------------------------------------------------------------------------------

def define_fonte_do_sistema(app, font_size):
    font = app.font()
    font.setPointSize(font_size)
    app.setFont(font)

def initialize_system():
    global window, app

    app = QtWidgets.QApplication(sys.argv)
    engine = create_engine('sqlite:///Banco_Dados\\banco_Street_On_Fire.db')

    # Cria as Tabelas no banco
    Base.metadata.create_all(engine)

    # Cria a Sessão
    Session = sessionmaker(bind=engine)
    session = Session()

    # Reinicie as variáveis globais
    window = None

    loading_screen = TelaCarregamento()
    loading_screen.show()

    window = ChecklistApp(session)

    loading_screen.set_tela_window(window)
    loading_screen.start_loading()

if __name__ == '__main__':

    initialize_system()  # Chame a função de inicialização
    # Define o tamanho da fonte globalmente (por exemplo, tamanho 14)
    define_fonte_do_sistema(app, 13)
            
    sys.exit(app.exec_())

