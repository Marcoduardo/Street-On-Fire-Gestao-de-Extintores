import os, requests, tempfile, time
from datetime import date, timedelta
from Classes.Classes_Modelos import Extintor, Registro
from Classes.Classes_Selecao import (
    StatusExtintoresAtivos, StatusExtintoresManutencao, StatusExtintoresDescartados, 
    StatusExtintoresVazios, StatusExtintoresVencidos, StatusExtintoresAVencer
    ) 
from PyQt5.QtGui import QIcon, QMovie
from PyQt5.QtCore import Qt, QTimer,QSize
from PyQt5.QtWidgets import (
    QVBoxLayout, QAction, QWidget, QLabel, QMenu, QFrame, 
    QPushButton, QHBoxLayout, QApplication, QSizePolicy,
    QProgressBar, 
)

class MenuCreator:
    def __init__(self, parent, session):
        self.parent = parent
        self.session = session

    def cria_menu(self):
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
        self.baixa_icone(icon_url, icon_filename)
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
        self.cria_submenus(main_menu)

        # Adicionar separador
        spacer = QAction("", menu_bar)
        spacer.setSeparator(True)
        spacer.setDisabled(True)
        menu_bar.addAction(spacer)

        # Aplicar estilos
        self.aplica_estilos_menu(menu_bar)

    def cria_submenus(self, parent_menu):
        # Criar submenus
        self.cria_submenu(parent_menu, "Checklist", [
            ("Novo Checklist", self.parent.form_registro_checklist),
            ("Checklist Registrados", self.parent.cria_aba_checklist_registrados)
        ])

        self.cria_submenu(parent_menu, "Extintor", [
            ("Novo Extintor", self.parent.form_cadastro_extintores),
            ("Extintores Cadastrados", self.parent.cria_aba_extintores_cadastrados)
        ])

        self.cria_submenu(parent_menu, "Responsável", [
            ("Novo Responsável", self.parent.form_cadastro_responsavel),
            ("Responsáveis Cadastrados", self.parent.cria_aba_responsaveis_cadastrados)
        ])

    def cria_submenu(self, parent_menu, submenu_title, submenu_items):
        submenu = parent_menu.addMenu(submenu_title)
        for item_title, action_func in submenu_items:
            self.cria_menu_item(submenu, item_title, action_func)

    def cria_menu_item(self, menu, item_title, action_func):
        action = QAction(item_title, self.parent)
        action.triggered.connect(action_func)
        menu.addAction(action)

    def aplica_estilos_menu(self, menu_bar):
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

    def baixa_icone(self, url, filename):
        # Verificar se a imagem já existe na pasta temporária
        if not os.path.isfile(filename):
            # Verificar a conectividade à Internet antes de tentar fazer o download do ícone
            if self.verifica_conexao_internet():
                # Fazer o download da imagem se ainda não estiver baixada
                response = requests.get(url)
                if response.status_code == 200:
                    with open(filename, 'wb') as file:
                        file.write(response.content)
            else:
                print(f"Sem conexão com a Internet. Ícone {url} não será carregado.")

    def verifica_conexao_internet(self):
        try:
            response = requests.get("https://www.google.com", timeout=5)
            if response.status_code == 200:
                return True
            else:
                print(f"A conexão com a internet retornou um código de status {response.status_code}. Verifique sua conexão.")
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

        self.cria_contadores()
        self.cria_botao_atualizar()

    def cria_contadores(self):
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
        contador_frame.setStyleSheet("background-color: #e74c3c; color: white; border: 1px solid #c0392b; border-radius: 5px; padding: 5px; margin: 5px;")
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

    def cria_botao_atualizar(self):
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

class TelaCarregamento(QWidget):
    def __init__(self, gif_size=QSize(600, 400)):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.setup_ui(gif_size)
        self.setup_loading_messages()

    def setup_ui(self, gif_size):
        layout = QVBoxLayout()

        gif_path = os.path.join(tempfile.gettempdir(), "temp_icons", "loading.gif")

        if not os.path.exists(gif_path):
            gif_url = "https://usagif.com/wp-content/uploads/loading-15.gif"
            temp_dir = os.path.join(tempfile.gettempdir(), "temp_icons")
            os.makedirs(temp_dir, exist_ok=True)
            gif_path = os.path.join(temp_dir, "loading.gif")
            self.download_gif(gif_url, gif_path)

        self.movie = QMovie(gif_path)
        self.movie.setScaledSize(gif_size)

        gif_label = QLabel()
        gif_label.setMovie(self.movie)
        self.movie.start()

        layout.addWidget(gif_label, alignment=Qt.AlignCenter)

        progress_layout = QHBoxLayout()

        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(
            """
            QProgressBar {
                border: 2px solid #3498db;
                border-radius: 5px;
                background-color: #ecf0f1;
                text-align: center;
                color: #2c3e50;
            }

            QProgressBar::chunk {
                background-color: #2ecc71;
            }
            """
        )

        progress_layout.addWidget(self.progress_bar)
        self.progress_bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.percentage_label = QLabel("0%")
        self.percentage_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        progress_layout.addWidget(self.percentage_label)

        layout.addLayout(progress_layout)

        self.setLayout(layout)

    def setup_loading_messages(self):
        self.loading_messages = [
            "Verificando Extintores...",
            "Verificando Checklists...",
            "Carregando Recursos do Street On Fire...",
            "Preparando o Street On Fire...",
            "Iniciando o Street On Fire..."
        ]
        self.current_message_index = 0

        self.message_timer = QTimer(self)
        self.message_timer.timeout.connect(self.update_loading_message)
        self.message_timer.start(1000)

    def set_tela_window(self, window):
        self.window = window

    def update_loading_message(self):
        self.progress_bar.setFormat(self.loading_messages[self.current_message_index])
        self.current_message_index = (self.current_message_index + 1) % len(self.loading_messages)

    def start_loading(self):
        max_progress = 101
        update_interval = 6

        for i in range(max_progress + 1):
            self.progress_bar.setValue(i)
            self.percentage_label.setText(f"{i}%")
            self.progress_bar.setFormat(f"{self.loading_messages[self.current_message_index]}")
            QApplication.processEvents()

            if i < max_progress:
                time.sleep(update_interval / 300.0)

        self.close()

        if self.window:
            self.window.show()

    def download_gif(self, url, file_path):
        if not os.path.exists(file_path):
            try:
                response = requests.get(url, stream=True)
                response.raise_for_status()

                with open(file_path, 'wb') as file:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            file.write(chunk)
            except (requests.exceptions.RequestException, Exception) as e:
                print(f"Erro ao fazer o download do GIF: {e}")