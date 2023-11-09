import sys, os, requests, tempfile
from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from Classes.Classes_Modelos import Base, Extintor, Registro
from Classes.Classes_Extintores import CadastroExtintor, ExtintoresCadastrados
from Classes.Classes_Checklists import RegistroChecklist, ChecklistRegistrados
from Classes.Classes_Responsaveis import ResponsaveisCadastrados, FormularioResponsavel
from Classes.Classes_Notificacoes_Manutencao import Notificacoes
from Classes.Classes_Relatorio_Extintores import RelatoriosExtintorForm
from Classes.Classes_Selecao import (
    StatusExtintoresAtivos, StatusExtintoresManutencao, StatusExtintoresDescartados,
    StatusExtintoresVazios, StatusExtintoresVencidos, StatusExtintoresAVencer
)
from PyQt5 import QtWidgets
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QTabWidget, QVBoxLayout, QMainWindow, QAction, QWidget, QLabel, QMenu, QFrame,
    QPushButton, QHBoxLayout
)


class ChecklistApp(QMainWindow):
    def __init__(self, session):
        super().__init__()

        self.session = session
        self.tab_dict = {}

        self.setWindowTitle("Checklist de Extintores")
        self.setGeometry(100, 100, 1100, 900)

        self.menu_creator = MenuCreator(self, session)
        self.menu_creator.create_menu()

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
        formulario_responsavel = FormularioResponsavel(self.session, self)
        formulario_responsavel.exec_()

    # FUNÇÕES DE NOTIFICAÇÕES -----------------------------------------------------------------------------------------------------

    def form_notificacoes(self):
        notificacoes = Notificacoes(self, self.session)
        notificacoes.exec_()

    # FIM DAS FUNCOES DA CLASSE PRINCIPAL -------------------------------------------------------------------------------------------


class MenuCreator:
    def __init__(self, parent, session):
        self.parent = parent
        self.session = session

    def create_menu(self):
        # Configurar o menu principal
        menu_bar = self.parent.menuBar()
        self.temp_folder = os.path.join(tempfile.gettempdir(), "temp_icons")
        if not os.path.exists(self.temp_folder):
            os.makedirs(self.temp_folder)

        icon_urls = {
            "main_menu": "https://cdn-icons-png.flaticon.com/512/54/54878.png",
        }

        menu_bar.clear()
        main_menu = QMenu(self.parent)
        menu_bar.addMenu(main_menu)

        icon_url = icon_urls["main_menu"]
        icon_filename = os.path.join(self.temp_folder, os.path.basename(icon_url))
        self.download_icon(icon_url, icon_filename)
        main_menu.setIcon(QIcon(icon_filename))

        # Adicionar ação de notificações
        notification_action = QAction("Avisos de Manutenção", self.parent)
        notification_action.triggered.connect(self.parent.form_notificacoes)
        menu_bar.addAction(notification_action)

        # Adicionar ação de notificações
        relatorios_action = QAction("Relatorios de Extintores", self.parent)
        relatorios_action.triggered.connect(self.parent.form_registro_extintor)
        menu_bar.addAction(relatorios_action)

        # Criar submenus
        self.create_submenus(main_menu)

        # Adicionar separador
        spacer = QAction("", menu_bar)
        spacer.setSeparator(True)
        spacer.setDisabled(True)
        menu_bar.addAction(spacer)

        # Aplicar estilos
        self.apply_menu_styles(menu_bar)

    def create_submenus(self, parent_menu):
        # Criar submenus
        self.create_submenu(parent_menu, "Checklist", [
            ("Novo Checklist", self.parent.form_registro_checklist),
            ("Checklist Registrados", self.parent.cria_aba_checklist_registrados)
        ])

        self.create_submenu(parent_menu, "Extintor", [
            ("Novo Extintor", self.parent.form_cadastro_extintores),
            ("Extintores Cadastrados", self.parent.cria_aba_extintores_cadastrados)
        ])

        self.create_submenu(parent_menu, "Responsável", [
            ("Novo Responsável", self.parent.form_cadastro_responsavel),
            ("Responsáveis Cadastrados", self.parent.cria_aba_responsaveis_cadastrados)
        ])

    def create_submenu(self, parent_menu, submenu_title, submenu_items):
        submenu = parent_menu.addMenu(submenu_title)
        for item_title, action_func in submenu_items:
            self.create_menu_item(submenu, item_title, action_func)

    def create_menu_item(self, menu, item_title, action_func):
        action = QAction(item_title, self.parent)
        action.triggered.connect(action_func)
        menu.addAction(action)

    def apply_menu_styles(self, menu_bar):
        # Definir estilos CSS para o menu
        main_menu_style = """
            QMenu {
                background-color: #1E2A38;
                border: 2px solid #445569;
            }
        """

        menu_item_style = """
            QMenu::item {
                background-color: #1E2A38;
                color: white;
                padding: 10px 20px;
            }

            QMenu::item:selected {
                background-color: #2C3E50;
            }
        """

        menu_title_style = """
            QMenuBar::title,
            QMenu::title {
                background-color: #1E2A38;
                color: white;
                padding: 8px;
                font-size: 20px;
                border: 2px solid #445569;
            }
        """

        menu_bar.setStyleSheet(main_menu_style + menu_item_style + menu_title_style)

    def download_icon(self, url, filename):
        # Verificar se a imagem já existe na pasta temporária
        if not os.path.isfile(filename):
            # Verificar a conectividade à Internet antes de tentar fazer o download do ícone
            if self.check_internet_connection():
                # Fazer o download da imagem se ainda não estiver baixada
                response = requests.get(url)
                if response.status_code == 200:
                    with open(filename, 'wb') as file:
                        file.write(response.content)
            else:
                print(f"Sem conexão com a Internet. Ícone {url} não será carregado.")

    def check_internet_connection(self):
        try:
            response = requests.get("https://www.google.com", timeout=5)
            if response.status_code == 200:
                return True
            else:
                print(
                    f"A conexão com a internet retornou um código de status {response.status_code}. Verifique sua conexão.")
                return False
        except requests.exceptions.ConnectionError:
            print("Não foi possível se conectar à internet. Verifique sua conexão.")
            return False
        except requests.exceptions.Timeout:
            print("A solicitação excedeu o tempo limite de leitura. Verifique sua conexão ou ajuste o tempo limite.")
            return False
        except requests.exceptions.RequestException as e:
            print(f"Ocorreu um erro ao fazer a solicitação: {e}")
            return False


class ContadoresTab(QWidget):
    def __init__(self, session, tabWidget):
        super().__init__()
        self.session = session
        self.tabWidget = tabWidget
        self.layout = QVBoxLayout()
        self.setStyleSheet("""
            background-color: #ecf0f1;
            font-family: Arial, sans-serif;
        """)

        self.create_counters()
        self.create_update_button()

    def create_counters(self):
        # Adicione os contadores à aba "Contadores"
        status_contadores = {
            "Extintor - Ativo": 0,
            "Extintor - Em Manutenção": 0,
            "Extintor - Descartado": 0,
            "Extintor - Vazio": 0,
        }

        for status in status_contadores.keys():
            count = self.session.query(Extintor).filter(Extintor.status == status).count()
            status_contadores[status] = count

        contador_layout = QHBoxLayout()
        for i, (status, count) in enumerate(status_contadores.items()):
            contador_label = QLabel(f"{status}: {count}")
            contador_label.setAlignment(Qt.AlignCenter)
            # Estilo para fontes ousadas e alteração da família de fontes
            contador_label.setStyleSheet(
                f"background-color: {'#3498db' if i % 2 == 0 else '#2980b9'}; color: white; border: 1px solid #2c3e50; border-radius: 5px; padding: 5px; margin: 5px; font-weight: bold; font-family: Arial, sans-serif; font-size: 14px;"
            )
            contador_label.setObjectName(status)

            if status == "Extintor - Ativo":
                contador_label.mousePressEvent = self.open_status_extintores_ativos
            elif status == "Extintor - Em Manutenção":
                contador_label.mousePressEvent = self.open_status_extintores_manutencao
            elif status == "Extintor - Descartado":
                contador_label.mousePressEvent = self.open_status_extintores_descartados
            elif status == "Extintor - Vazio":
                contador_label.mousePressEvent = self.open_status_extintores_vazios

            contador_layout.addWidget(contador_label)

        self.layout.addLayout(contador_layout)

        # Nova contagem de extintores vencidos e próximos a vencer
        extintores_vencidos = 0
        extintores_proximos_vencer = 0
        today = date.today()
        limite_vencimento = today + timedelta(days=30)

        registros = self.session.query(Registro).filter(Registro.baixa == False).all()

        for registro in registros:
            if registro.validade_manutencao is not None:
                if registro.validade_manutencao < today:
                    extintores_vencidos += 1
                elif today < registro.validade_manutencao <= limite_vencimento:
                    extintores_proximos_vencer += 1

        contador_frame = QFrame()
        contador_frame.setStyleSheet(
            "background-color: #e74c3c; color: white; border: 1px solid #c0392b; border-radius: 5px; padding: 5px; margin: 5px;")
        contador_layout = QHBoxLayout()

        # Estilo para fontes ousadas e alteração da família de fontes para os contadores de extintores vencidos e a vencer
        contador_label_vencidos = QLabel(f"Extintores Vencidos: {extintores_vencidos}")
        contador_label_vencidos.setAlignment(Qt.AlignCenter)
        contador_label_vencidos.setObjectName("contador_label_vencidos")
        contador_label_vencidos.mousePressEvent = self.open_status_extintores_vencidos
        contador_label_vencidos.setStyleSheet(
            "background-color: #e74c3c; color: white; border: 1px solid #c0392b; border-radius: 5px; padding: 5px; margin: 5px; font-weight: bold; font-family: Arial, sans-serif; font-size: 14px;"
        )

        contador_label_proximos_vencer = QLabel(f"Extintores Próximos a Vencer: {extintores_proximos_vencer}")
        contador_label_proximos_vencer.setAlignment(Qt.AlignCenter)
        contador_label_proximos_vencer.setObjectName("contador_label_proximos_vencer")
        contador_label_proximos_vencer.mousePressEvent = self.open_status_extintores_a_vencer
        contador_label_proximos_vencer.setStyleSheet(
            "background-color: #e74c3c; color: white; border: 1px solid #c0392b; border-radius: 5px; padding: 5px; margin: 5px; font-weight: bold; font-family: Arial, sans-serif; font-size: 14px;"
        )

        contador_layout.addWidget(contador_label_vencidos)
        contador_layout.addWidget(contador_label_proximos_vencer)
        contador_frame.setLayout(contador_layout)

        self.layout.addWidget(contador_frame)

    def open_status_extintores_ativos(self, event):
        status_extintores_ativos_dialog = StatusExtintoresAtivos(self.session)
        status_extintores_ativos_dialog.exec_()

    def open_status_extintores_manutencao(self, event):
        status_extintores_manutencao_dialog = StatusExtintoresManutencao(self.session)
        status_extintores_manutencao_dialog.exec_()

    def open_status_extintores_descartados(self, event):
        status_extintores_descartados_dialog = StatusExtintoresDescartados(self.session)
        status_extintores_descartados_dialog.exec_()

    def open_status_extintores_vazios(self, event):
        status_extintores_vazios_dialog = StatusExtintoresVazios(self.session)
        status_extintores_vazios_dialog.exec_()

    def open_status_extintores_vencidos(self, event):
        status_extintores_vencidos_dialog = StatusExtintoresVencidos(self.session)
        status_extintores_vencidos_dialog.exec_()

    def open_status_extintores_a_vencer(self, event):
        status_extintores_a_vencer_dialog = StatusExtintoresAVencer(self.session)
        status_extintores_a_vencer_dialog.exec_()

    def create_update_button(self):
        button_layout = QVBoxLayout()
        self.update_counters_button = QPushButton("Atualizar Contadores")
        self.update_counters_button.clicked.connect(self.atualizar_contadores)
        self.update_counters_button.setObjectName("updateButton")
        self.update_counters_button.setStyleSheet(
            """
            QPushButton#updateButton {
                background-color: #2ecc71;
                color: white;
                border: 1px solid #27ae60;
                border-radius: 5px;
                padding: 5px;
                margin: 5px;
            }
            QPushButton#updateButton:hover {
                background-color: #27ae60;
            }
            """
        )

        button_layout.addWidget(self.update_counters_button)
        self.layout.addLayout(button_layout)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(self.layout)

    def atualizar_contadores(self):
        # Atualize os contadores com os novos valores
        status_contadores = {
            "Extintor - Ativo": 0,
            "Extintor - Em Manutenção": 0,
            "Extintor - Descartado": 0,
            "Extintor - Vazio": 0,
        }

        for status, count in status_contadores.items():
            count = self.session.query(Extintor).filter(Extintor.status == status).count()
            status_contadores[status] = count

        # Atualize a contagem de extintores vencidos e próximos a vencer
        extintores_vencidos = 0
        extintores_proximos_vencer = 0
        today = date.today()
        limite_vencimento = today + timedelta(days=30)

        registros = self.session.query(Registro).filter(Registro.baixa == False).all()

        for registro in registros:
            if registro.validade_manutencao is not None:
                if registro.validade_manutencao < today:
                    extintores_vencidos += 1
                elif today < registro.validade_manutencao <= limite_vencimento:
                    extintores_proximos_vencer += 1

        # Atualize os rótulos dos contadores
        for widget in self.findChildren(QLabel):
            widget_name = widget.objectName()
            if widget_name in status_contadores:
                widget.setText(f"{widget_name}: {status_contadores[widget_name]}")

        for widget in self.findChildren(QLabel, "contador_label_vencidos"):
            widget.setText(f"Extintores Vencidos: {extintores_vencidos}")

        for widget in self.findChildren(QLabel, "contador_label_proximos_vencer"):
            widget.setText(f"Extintores Próximos a Vencer: {extintores_proximos_vencer}")


def define_fonte_do_sistema(app, font_size):
    font = app.font()
    font.setPointSize(font_size)
    app.setFont(font)


def main():
    app = QtWidgets.QApplication(sys.argv)
    engine = create_engine('sqlite:///Banco_Dados\\checklist_extintores.db')

    # Cria as Tabelas no banco
    Base.metadata.create_all(engine)

    # Cria a Sessão
    Session = sessionmaker(bind=engine)
    session = Session()

    # Define a fonte do sistema
    define_fonte_do_sistema(app, 13)

    # Cria a janela e executa o programa
    window = ChecklistApp(session)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()