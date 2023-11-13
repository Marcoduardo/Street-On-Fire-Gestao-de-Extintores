import os, requests, tempfile
from Classes.Classes_Modelos import Extintor, Responsavel, Registro, Local, ChecklistItem
from datetime import date, timedelta
from sqlalchemy import func
from PyQt5.QtGui import QColor, QFont, QIcon
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QPushButton, QTableWidgetItem, QHeaderView,  QLineEdit,
    QVBoxLayout, QDialog, QTableWidget, QSizePolicy, QAbstractItemView,
    QHBoxLayout, QMessageBox, QScrollArea, QInputDialog, QGroupBox, QTabWidget,
    QTableWidgetItem, QWidget, QLabel
)

class SelecaoResponsavel(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.selected_responsavel = None

        self.setWindowTitle("Street On Fire - Seleção de Responsavel")
        self.setFixedSize(800, 500)  # Ajuste o tamanho conforme necessário
        self.setStyleSheet("background-color: #b1d0e5;")

        self.responsaveis = []

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Responsáveis Cadastrados")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_responsavel)

        # Tabela de Responsáveis
        self.table = QTableWidget()
        self.table.setColumnCount(1)
        self.table.setHorizontalHeaderLabels(["Nome"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        # Botão "Selecionar"
        self.select_button = QPushButton("Selecionar")
        self.select_button.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #0056a3;
            }
        """)
        self.select_button.clicked.connect(self.select_responsavel)
        self.table.doubleClicked.connect(self.select_responsavel)

        # Layout
        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.select_button)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_responsaveis()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def load_responsaveis(self, responsaveis=None):
        if responsaveis is not None:
            self.responsaveis = responsaveis
        else:
            self.responsaveis = self.session.query(Responsavel).all()

        if not self.responsaveis:
            return  # Não há responsaveis no banco de dados

        self.table.setRowCount(len(self.responsaveis))

        for row, responsavel in enumerate(self.responsaveis):
            self.table.setItem(row, 0, QTableWidgetItem(str(responsavel.nome)))  # Converte o nome para string

        # Configurar a largura da coluna para preencher todo o espaço disponível na tabela
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Aplicar estilo após preencher a tabela
        self.configure_table_style(self.table)

    def search_responsavel(self):
        search_text = self.search_input.text().strip()

        # Consulta os responsáveis com base no texto de pesquisa em tempo real
        if search_text.isdigit():
            responsaveis = self.session.query(Responsavel).filter(Responsavel.nome == search_text).all()
        else:
            responsaveis = self.session.query(Responsavel).filter(Responsavel.nome.ilike(f'%{search_text}%')).all()  # Alterado de 'like' para 'ilike' para ser case-insensitive

        self.table.setRowCount(len(responsaveis))

        for row, responsavel in enumerate(responsaveis):
            self.table.setItem(row, 0, QTableWidgetItem(responsavel.nome))  # Não é necessário converter para string

        # Configurar a largura da coluna para preencher todo o espaço disponível na tabela
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Aplicar estilo após preencher a tabela
        self.configure_table_style(self.table)

    def select_responsavel(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            self.selected_responsavel = self.table.item(selected_row, 0).text()
            self.accept()  # Fecha a janela de seleção de produtos

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"  # Alternar cores de fundo

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)                  

class SelecaoExtintores(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.selected_extintor = None

        self.setWindowTitle("Street On Fire - Seleção de Extintores")
        self.setFixedSize(1000, 500)  # Ajuste o tamanho conforme necessário

        self.extintores = []
        
        # Campo de pesquisa por código de barras
        self.search_codigo_barras_input = QLineEdit()
        self.search_codigo_barras_input.setPlaceholderText("Pesquisar por Código de Barra")
        self.search_codigo_barras_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_codigo_barras_input.textChanged.connect(self.search_extintores_codigo_barras)
        
        # Campo de pesquisa geral
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        # Tabela de Extintores
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Código", "Localização", "Tipo", "Status do Extintor", "Cod. Barras"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        # Botão "Selecionar"
        self.select_button = QPushButton("Selecionar")
        self.select_button.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #0056a3;
            }
        """)
        self.select_button.clicked.connect(self.select_extintor)
        self.table.doubleClicked.connect(self.select_extintor)

        # Layout
        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_codigo_barras_input)
        search_layout.addWidget(self.select_button)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def select_extintor(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            self.selected_extintor = self.table.item(selected_row, 0).text()
            self.accept()  # Fecha a janela de seleção de produtos

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).all()

        if not self.extintores:
            return  # Não há extintores no banco de dados

        self.table.setRowCount(len(self.extintores))

        for row, extintor in enumerate(self.extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))  # Converte o ID para string
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.status))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.codigo_barras))

        # Configurar a largura da coluna para preencher todo o espaço disponível na tabela
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Aplicar estilo após preencher a tabela
        self.configure_table_style(self.table)
        
    def search_extintores(self):
        search_text = self.search_input.text().strip()
        
        # Verifique se o texto de pesquisa é um número (ID)
        if search_text.isdigit():
            extintores = self.session.query(Extintor).filter(Extintor.id == int(search_text)).all()
        else:
            extintores = self.session.query(Extintor).filter(Extintor.localizacao.ilike(f'%{search_text}%') | Extintor.tipo.ilike(f'%{search_text}%')).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))  # Converte o ID para string
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.status))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.codigo_barras))

        # Configurar a largura da coluna para preencher todo o espaço disponível na tabela
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Aplicar estilo após preencher a tabela
        self.configure_table_style(self.table)
        
    def search_extintores_codigo_barras(self):
        search_codigo_barras = self.search_codigo_barras_input.text().strip()

        extintores = []

        # Procurar por código de barras
        extintores = self.session.query(Extintor).filter(Extintor.codigo_barras.ilike(f'%{search_codigo_barras}%')).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))  # Converte o ID para string
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.status))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.codigo_barras))
            
        # Configurar a largura da coluna para preencher todo o espaço disponível na tabela
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Aplicar estilo após preencher a tabela
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"  # Alternar cores de fundo

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class SelecaoLocais(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session

        self.resize(500, 600)
        self.setWindowTitle("Street On Fire - Seleção de Locais/Setores")
        self.selected_local = None

        self.table = QTableWidget()
        self.table.setColumnCount(1)
        self.table.setHorizontalHeaderLabels(["Locais/Setores"])

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidget(self.table)
        self.scroll_area.setWidgetResizable(True)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Locais/Setores")
        self.search_input.setStyleSheet("QLineEdit { border: 1px solid #ccc; border-radius: 5px; padding: 5px; font-size: 16px; }")
        self.search_input.textChanged.connect(self.search_items)

        self.add_button = QPushButton("Adicionar Locais/Setores")
        self.add_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border: none; padding: 5px 10px; border-radius: 5px; font-size: 16px; }")
        self.add_button.clicked.connect(self.add_local)

        self.select_button = QPushButton("Selecionar")
        self.select_button.setStyleSheet("QPushButton { background-color: #0078d4; color: white; border: none; padding: 5px 10px; border-radius: 5px; font-size: 16px; }")
        self.select_button.clicked.connect(self.select_local)
        self.table.doubleClicked.connect(self.select_local)

        layout = QVBoxLayout()
        layout.addWidget(self.search_input)
        layout.addWidget(self.scroll_area)
        layout.addWidget(self.select_button)
        layout.addWidget(self.add_button)

        self.scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.setLayout(layout)

        self.load_items()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def load_items(self):
        locais = self.session.query(Local).order_by(Local.name).all()
        self.items = [local.name for local in locais]
        self.table.setRowCount(len(self.items))

        for row, item in enumerate(self.items):
            item_widget = QTableWidgetItem(item)
            item_widget.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 0, item_widget)

        self.aplicar_estilo_tabela(self.table)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def search_items(self):
        search_text = self.search_input.text().strip()
        filtered_items = [item for item in self.items if search_text.lower() in item.lower()]
        self.table.setRowCount(len(filtered_items))

        for row, item in enumerate(filtered_items):
            item_widget = QTableWidgetItem(item)
            item_widget.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 0, item_widget)

    def add_local(self):
        local_nome, ok = QInputDialog.getText(self, "Adicionar Locais/Setores", "Nome do Local/Setor:")

        if ok and local_nome:
            local_nome = local_nome.strip()
            if local_nome:
                # Verifique se o local já existe
                existing_local = self.session.query(Local).filter_by(name=local_nome).first()
                if existing_local:
                    QMessageBox.warning(self, "Local/Setor Existente", "Este Local/Setor já existe.")
                else:
                    # Adicione o novo local ao banco de dados
                    new_local = Local(name=local_nome)
                    self.session.add(new_local)
                    self.session.commit()
                    QMessageBox.information(self, "Local/Setor Adicionado", "O novo local/setor foi adicionado com sucesso.")
                    self.load_items()

    def select_local(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            self.selected_local = self.table.item(selected_row, 0).text()
            self.accept()

    def aplicar_estilo_tabela(self, table):
            for row in range(table.rowCount()):
                if row % 2 == 0:
                    background_color = "#ffffff"  # Cor para linhas pares (branca)
                else:
                    background_color = "#a0c1e5"  # Cor para linhas ímpares (cinza claro)

                for col in range(table.columnCount()):
                    item = table.item(row, col)
                    if item is not None:
                        item.setBackground(QColor(background_color))

class StatusExtintoresAtivos(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores Ativos")
        self.setFixedSize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores Ativos")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Código Extintor", "Localização", "Tipo", "Peso", "Data Fabricação", "Data Validade", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.itemClicked.connect(self.mostra_detalhes_extintor)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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

    def mostra_detalhes_extintor(self, item):
        row = item.row()
        extintor_id = self.table.item(row, 0).text()
        extintor = self.session.query(Extintor).filter_by(id=extintor_id).first()

        if extintor:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesExtintor(extintor, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Extintor")
            self.details_dialog.exec_()

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Ativo").all()
        self.table.setRowCount(len(self.extintores))

        for row, extintor in enumerate(self.extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))  
            self.table.setItem(row, 3, QTableWidgetItem(f"{extintor.peso} kg"))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()

        if not search_text:
            self.load_extintores()  # Carregar todos os extintores quando a pesquisa está vazia
            return

        extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Ativo").filter(
            (Extintor.localizacao.ilike(f'%{search_text}%')) |
            (Extintor.tipo.ilike(f'%{search_text}%')) |
            (Extintor.peso.ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_fabricacao).ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_validade).ilike(f'%{search_text}%'))
        ).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.peso))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class StatusExtintoresManutencao(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores na Manutenção")
        self.resize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores em Manutenção")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Codigo Extintor", "Localização", "Tipo", "Peso", "Data Fabricação", "Data Validade", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.itemClicked.connect(self.mostra_detalhes_extintor)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def mostra_detalhes_extintor(self, item):
        row = item.row()
        extintor_id = self.table.item(row, 0).text()
        extintor = self.session.query(Extintor).filter_by(id=extintor_id).first()

        if extintor:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesExtintor(extintor, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Extintor")
            self.details_dialog.exec_()

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Em Manutenção").all()
        self.table.setRowCount(len(self.extintores))

        for row, extintor in enumerate(self.extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(f"{extintor.peso} kg"))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()

        if not search_text:
            self.load_extintores()  # Carregar todos os extintores quando a pesquisa está vazia
            return

        extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Em Manutenção").filter(
            (Extintor.localizacao.ilike(f'%{search_text}%')) |
            (Extintor.tipo.ilike(f'%{search_text}%')) |
            (Extintor.peso.ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_fabricacao).ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_validade).ilike(f'%{search_text}%'))
        ).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.peso))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class StatusExtintoresDescartados(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores Descartados")
        self.resize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores Descartados")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Codigo Extintor", "Localização", "Tipo", "Peso", "Data Fabricação", "Data Validade", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.itemClicked.connect(self.mostra_detalhes_extintor)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def mostra_detalhes_extintor(self, item):
        row = item.row()
        extintor_id = self.table.item(row, 0).text()
        extintor = self.session.query(Extintor).filter_by(id=extintor_id).first()

        if extintor:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesExtintor(extintor, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Extintor")
            self.details_dialog.exec_()

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Descartado").all()
        self.table.setRowCount(len(self.extintores))

        for row, extintor in enumerate(self.extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(f"{extintor.peso} kg"))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()

        if not search_text:
            self.load_extintores()  # Carregar todos os extintores quando a pesquisa está vazia
            return

        extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Descartado").filter(
            (Extintor.localizacao.ilike(f'%{search_text}%')) |
            (Extintor.tipo.ilike(f'%{search_text}%')) |
            (Extintor.peso.ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_fabricacao).ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_validade).ilike(f'%{search_text}%'))
        ).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.peso))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class StatusExtintoresVazios(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores Vazios")
        self.resize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores Vazios")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Codigo Extintor", "Localização", "Tipo", "Peso", "Data Fabricação", "Data Validade", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.itemClicked.connect(self.mostra_detalhes_extintor)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def mostra_detalhes_extintor(self, item):
        row = item.row()
        extintor_id = self.table.item(row, 0).text()
        extintor = self.session.query(Extintor).filter_by(id=extintor_id).first()

        if extintor:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesExtintor(extintor, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Extintor")
            self.details_dialog.exec_()

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Vazio").all()
        self.table.setRowCount(len(self.extintores))

        for row, extintor in enumerate(self.extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(f"{extintor.peso} kg"))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()

        if not search_text:
            self.load_extintores()  # Carregar todos os extintores quando a pesquisa está vazia
            return

        extintores = self.session.query(Extintor).filter(Extintor.status == "Extintor - Vazio").filter(
            (Extintor.localizacao.ilike(f'%{search_text}%')) |
            (Extintor.tipo.ilike(f'%{search_text}%')) |
            (Extintor.peso.ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_fabricacao).ilike(f'%{search_text}%')) |
            (func.strftime('%d-%m-%Y', Extintor.data_validade).ilike(f'%{search_text}%'))
        ).all()

        self.table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.table.setItem(row, 1, QTableWidgetItem(extintor.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(extintor.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(extintor.peso))
            self.table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d-%m-%Y')))
            self.table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d-%m-%Y')))
            self.table.setItem(row, 6, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class StatusExtintoresVencidos(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores Vencidos")
        self.resize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores Vencidos")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["Código Extintor", "Localização", "Tipo", "Status", "Responsavel", "Data Registro", "Data Manutenção", "Data Validade"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)

        self.table.itemClicked.connect(self.mostra_detalhes_checklist)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores_vencidos()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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

    def mostra_detalhes_checklist(self, item):
        row = item.row()
        registro_id = self.table.item(row, 0).text()
        registro = self.session.query(Registro).filter_by(extintor_id=registro_id).first()

        if registro:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesChecklistSelecao(registro, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Checklist")
            self.details_dialog.exec_()

    def load_extintores_vencidos(self):
        # Consulte a tabela de registros para obter os dados relevantes
        registros = self.session.query(Registro).filter(Registro.baixa == False).all()

        # Filtre os registros para encontrar os extintores vencidos com base na sua lógica
        today = date.today()
        extintores_vencidos = [registro for registro in registros if registro.validade_manutencao and registro.validade_manutencao < today]

        # Configurar a tabela
        self.table.setRowCount(len(extintores_vencidos))

        for row, registro in enumerate(extintores_vencidos):
            date_format = '%d-%m-%Y'  # Use o formato correto (dia-mês-ano)
            self.table.setItem(row, 0, QTableWidgetItem(str(registro.extintor_id)))
            self.table.setItem(row, 1, QTableWidgetItem(registro.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(registro.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(registro.status_extintor))
            self.table.setItem(row, 4, QTableWidgetItem(registro.responsavel))
            self.table.setItem(row, 5, QTableWidgetItem(registro.data_registro.strftime(date_format)))
            self.table.setItem(row, 6, QTableWidgetItem(registro.data_manutencao.strftime(date_format) if registro.data_manutencao else 'N/A'))
            self.table.setItem(row, 7, QTableWidgetItem(registro.validade_manutencao.strftime(date_format) if registro.validade_manutencao else 'N/A'))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()
        
        # Consulte a tabela de registros para obter os dados relevantes
        registros = self.session.query(Registro).all()
        
        # Filtre os registros para encontrar os extintores vencidos com base na sua lógica
        today = date.today()
        limite_vencimento = today + timedelta(days=30)
        extintores_vencidos = [registro for registro in registros if registro.validade_manutencao and registro.validade_manutencao < today]
        
        # Filtre ainda mais com base no texto de pesquisa (substitua com sua própria lógica de pesquisa)
        extintores_pesquisados = [registro for registro in extintores_vencidos if search_text in registro.localizacao.lower() or
                                search_text in registro.tipo.lower() or
                                search_text in registro.status_extintor.lower() or
                                search_text in registro.responsavel.lower()]
        
        # Configurar a tabela com os resultados da pesquisa
        self.table.setRowCount(len(extintores_pesquisados))
        
        for row, registro in enumerate(extintores_pesquisados):
            date_format = '%d-%m-%Y'  # Use o formato correto (dia-mês-ano)
            self.table.setItem(row, 0, QTableWidgetItem(str(registro.extintor_id)))
            self.table.setItem(row, 1, QTableWidgetItem(registro.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(registro.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(registro.status_extintor))
            self.table.setItem(row, 4, QTableWidgetItem(registro.responsavel))
            self.table.setItem(row, 5, QTableWidgetItem(registro.data_registro.strftime(date_format)))
            self.table.setItem(row, 6, QTableWidgetItem(registro.data_manutencao.strftime(date_format) if registro.data_manutencao else 'N/A'))
            self.table.setItem(row, 7, QTableWidgetItem(registro.validade_manutencao.strftime(date_format) if registro.validade_manutencao else 'N/A'))
        
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class StatusExtintoresAVencer(QDialog):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.extintores = []
        self.details_dialog = None

        self.setWindowTitle("Street On Fire - Relatório de Extintores Próximos a Vencer")
        self.resize(1100, 500)

        # Campo de pesquisa
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Pesquisar Extintores Proximos do Vencimento")
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ccc;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 16px;
            }
        """)
        self.search_input.textChanged.connect(self.search_extintores)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["Código Extintor", "Localização", "Tipo", "Status", "Responsavel", "Data Registro", "Data Manutenção", "Data Validade"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.configure_table_style(self.table)
        
        self.table.itemClicked.connect(self.mostra_detalhes_checklist)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_extintores_avencer()

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
    def mostra_detalhes_checklist(self, item):
        row = item.row()
        registro_id = self.table.item(row, 0).text()
        registro = self.session.query(Registro).filter_by(extintor_id=registro_id).first()

        if registro:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesChecklistSelecao(registro, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Checklist")
            self.details_dialog.exec_()

    def load_extintores_avencer(self):
        # Consulte a tabela de registros para obter os dados relevantes
        registros = self.session.query(Registro).filter(Registro.baixa == False).all()

        # Filtre os registros para encontrar os extintores próximos a vencer com base na sua lógica
        today = date.today()
        limite_vencimento = today + timedelta(days=30)
        extintores_avencer = [registro for registro in registros if registro.validade_manutencao and today < registro.validade_manutencao <= limite_vencimento]

        # Configurar a tabela
        self.table.setRowCount(len(extintores_avencer))

        for row, registro in enumerate(extintores_avencer):
            date_format = '%d-%m-%Y'  # Use o formato correto (dia-mês-ano)
            self.table.setItem(row, 0, QTableWidgetItem(str(registro.extintor_id)))
            self.table.setItem(row, 1, QTableWidgetItem(registro.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(registro.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(registro.status_extintor))
            self.table.setItem(row, 4, QTableWidgetItem(registro.responsavel))
            self.table.setItem(row, 5, QTableWidgetItem(registro.data_registro.strftime(date_format)))
            self.table.setItem(row, 6, QTableWidgetItem(registro.data_manutencao.strftime(date_format) if registro.data_manutencao else 'N/A'))
            self.table.setItem(row, 7, QTableWidgetItem(registro.validade_manutencao.strftime(date_format) if registro.validade_manutencao else 'N/A'))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def search_extintores(self):
        search_text = self.search_input.text().strip()
        
        # Consulte a tabela de registros para obter os dados relevantes
        registros = self.session.query(Registro).all()
        
        # Filtre os registros para encontrar os extintores vencidos com base na sua lógica
        today = date.today()
        limite_vencimento = today + timedelta(days=30)
        extintores_avencer = [registro for registro in registros if registro.validade_manutencao and today < registro.validade_manutencao <= limite_vencimento]
        
        # Filtre ainda mais com base no texto de pesquisa (substitua com sua própria lógica de pesquisa)
        extintores_pesquisados = [registro for registro in extintores_avencer if search_text in registro.localizacao.lower() or
                                search_text in registro.tipo.lower() or
                                search_text in registro.status_extintor.lower() or
                                search_text in registro.responsavel.lower()]
        
        # Configurar a tabela com os resultados da pesquisa
        self.table.setRowCount(len(extintores_pesquisados))
        
        for row, registro in enumerate(extintores_pesquisados):
            date_format = '%d-%m-%Y'  # Use o formato correto (dia-mês-ano)
            self.table.setItem(row, 0, QTableWidgetItem(str(registro.extintor_id)))
            self.table.setItem(row, 1, QTableWidgetItem(registro.localizacao))
            self.table.setItem(row, 2, QTableWidgetItem(registro.tipo))
            self.table.setItem(row, 3, QTableWidgetItem(registro.status_extintor))
            self.table.setItem(row, 4, QTableWidgetItem(registro.responsavel))
            self.table.setItem(row, 5, QTableWidgetItem(registro.data_registro.strftime(date_format)))
            self.table.setItem(row, 6, QTableWidgetItem(registro.data_manutencao.strftime(date_format) if registro.data_manutencao else 'N/A'))
            self.table.setItem(row, 7, QTableWidgetItem(registro.validade_manutencao.strftime(date_format) if registro.validade_manutencao else 'N/A'))
        
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.configure_table_style(self.table)

    def configure_table_style(self, table):
        for row in range(table.rowCount()):
            background_color = "#ffffff" if row % 2 == 0 else "#a0c1e5"

            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item is not None:
                    item.setBackground(QColor(background_color))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

class DetalhesExtintor(QDialog):
    def __init__(self, extintor, session, main_window, parent=None):
        super().__init__(parent)
        self.extintor = extintor
        self.session = session
        self.main_window = main_window

        layout = QVBoxLayout()

        tab_widget = QTabWidget()

        details_widget = QWidget()
        details_layout = QVBoxLayout()

        codigo_label = QLabel(f"Código: {extintor.id}")
        codigo_label.setFont(QFont("Arial", 14, QFont.Bold))
        tipo_label = QLabel(f"Tipo de Extintor: {extintor.tipo}")
        localizacao_label = QLabel(f"Localização: {extintor.localizacao}")
        status_label = QLabel(f"Status do Extintor: {extintor.status}")
        codigo_barras_label = QLabel(f"Codigo de Barras: {extintor.codigo_barras}")
        data_fabricacao_label = QLabel(f"Data de Fabricação: {extintor.data_fabricacao.strftime('%d/%m/%Y')}")
        data_validade_label = QLabel(f"Data de Validade: {extintor.data_validade.strftime('%d/%m/%Y')}")
        peso_label = QLabel(f"Peso: {extintor.peso}")
        pressao_label = QLabel(f"Pressão: {extintor.pressao}")

        labels = [codigo_label, tipo_label, localizacao_label, status_label, codigo_barras_label,
                  data_fabricacao_label, data_validade_label, peso_label, pressao_label]

        for label in labels:
            label.setAlignment(Qt.AlignLeft)
            details_layout.addWidget(label)

        details_widget.setLayout(details_layout)

        tab_widget.addTab(details_widget, "Detalhes do Extintor")

        layout.addWidget(tab_widget)

        self.setLayout(layout)

        CSS = """
        QDialog {
            background-color: white;
            border: 1px solid #ccc;
        }

        QLabel {
            font-size: 16px;
            margin: 10px;
        }

        QPushButton {
            background-color: #0078d4;
            color: white;
            padding: 10px 20px;
            border: none;
            font-size: 16px;
        }

        QPushButton:hover {
            background-color: #0056b3;
        }

        QTabWidget {
            background-color: white;
            border: 1px solid #ccc;
        }

        QTabWidget QTabBar::tab {
            background-color: #33CCFF;
            color: white;
            font-size: 16px;
            border: none;
        }

        QTabWidget QTabBar::tab:selected {
            background-color: #0078d4;
        }
        """
        self.setStyleSheet(CSS)

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
        
class DetalhesChecklistSelecao(QDialog):
    def __init__(self, registro, session, main_window, parent=None):
        super().__init__(parent)
        self.registro = registro
        self.session = session
        self.main_window = main_window

        layout = QVBoxLayout()

        tab_widget = QTabWidget()

        details_widget = QWidget()
        details_layout = QVBoxLayout()

        extintor_id_label = QLabel(f"ID do Extintor: {registro.extintor_id if registro.extintor_id else 'N/A'}")
        tipo_label = QLabel(f"Tipo de Extintor: {registro.tipo if registro.tipo else 'N/A'}")
        localizacao_label = QLabel(f"Localização: {registro.localizacao if registro.localizacao else 'N/A'}")
        status_extintor_label = QLabel(f"Status do Extintor: {registro.status_extintor if registro.status_extintor else 'N/A'}")
        responsavel_label = QLabel(f"Tec. Segurança ou Responsável: {registro.responsavel if registro.responsavel else 'N/A'}")
        data_registro_label = QLabel(f"Data de Registro: {registro.data_registro.strftime('%d/%m/%Y') if registro.data_registro else 'N/A'}")
        data_manutencao_label = QLabel(f"Data de Manutenção: {registro.data_manutencao.strftime('%d/%m/%Y') if registro.data_manutencao else 'N/A'}")
        validade_manutencao_label = QLabel(f"Data de Validade: {registro.validade_manutencao.strftime('%d/%m/%Y') if registro.validade_manutencao else 'N/A'}")
        observacoes_label = QLabel(f"Observações: {registro.observacoes if registro.observacoes else 'N/A'}")

        details_layout.addWidget(extintor_id_label)
        details_layout.addWidget(tipo_label)
        details_layout.addWidget(localizacao_label)
        details_layout.addWidget(status_extintor_label)
        details_layout.addWidget(responsavel_label)
        details_layout.addWidget(data_registro_label)
        details_layout.addWidget(data_manutencao_label)
        details_layout.addWidget(validade_manutencao_label)
        details_layout.addWidget(observacoes_label)

        details_widget.setLayout(details_layout)

        tab_widget.addTab(details_widget, "Detalhes do Checklist")

        # Adicione uma nova aba para os itens do checklist
        checklist_items_tab = QWidget()
        checklist_items_layout = QVBoxLayout()

        checked_items_layout = QVBoxLayout()
        unchecked_items_layout = QVBoxLayout()

        checklist_items = self.session.query(ChecklistItem).filter_by(registro_id=registro.id).all()
        if checklist_items:
            for item in checklist_items:
                checklist_item_label = QLabel(item.description)
                checklist_item_label.setStyleSheet("font-size: 16px; margin: 5px;")

                if item.checked:
                    checked_items_layout.addWidget(checklist_item_label)
                else:
                    unchecked_items_layout.addWidget(checklist_item_label)

        if checked_items_layout.count() > 0:
            checked_items_group = QGroupBox("Itens Verificados")
            checked_items_group.setLayout(checked_items_layout)
            checklist_items_layout.addWidget(checked_items_group)

        if unchecked_items_layout.count() > 0:
            unchecked_items_group = QGroupBox("Itens Não Verificados ou Com Pendências")
            unchecked_items_group.setLayout(unchecked_items_layout)
            checklist_items_layout.addWidget(unchecked_items_group)

        if checked_items_layout.count() == 0 and unchecked_items_layout.count() == 0:
            no_items_label = QLabel("Nenhum item de checklist encontrado.")
            checklist_items_layout.addWidget(no_items_label)

        checklist_items_tab.setLayout(checklist_items_layout)

        tab_widget.addTab(checklist_items_tab, "Itens do Checklist")

        layout.addWidget(tab_widget)

        self.setLayout(layout)

        CSS = """
        QDialog {
            background-color: white;
            border: 1px solid #ccc;
        }

        QLabel {
            font-size: 16px;
            margin: 10px;
        }

        QPushButton {
            background-color: #0078d4;
            color: white;
            padding: 10px 20px;
            border: none;
            font-size: 16px;
        }

        QPushButton:hover {
            background-color: #0056b3;
        }

        QTabWidget {
            background-color: white;
            border: 1px solid #ccc;
        }

        QTabWidget QTabBar::tab {
            background-color: #33CCFF;
            color: white;
            font-size: 16px;
            border: none;
        }

        QTabWidget QTabBar::tab:selected {
            background-color: #0078d4;
        }
        """
        self.setStyleSheet(CSS)

        icon_url = "https://cdn-icons-png.flaticon.com/128/1366/1366558.png"

        web_icon = self.baixa_icones(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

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
