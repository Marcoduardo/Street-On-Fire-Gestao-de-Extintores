import re, os, tempfile, requests
from sqlalchemy import or_
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QColor, QIntValidator, QIcon
from Classes.Classes_Modelos import Responsavel
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import (
    QFormLayout, QSizePolicy, QHBoxLayout,
    QTableWidgetItem, QHeaderView, QTabWidget, QWidget, QVBoxLayout,
    QTableWidget, QTableWidgetItem, QSpacerItem,  QPushButton, QLabel,
    QLineEdit, QDialog, QMessageBox
)

class FormularioResponsavel(QDialog):
    def __init__(self, parent, session):
        super().__init__()

        self.parent = parent
        self.session = session

        self.setWindowTitle("Street On Fire - Cadastro de Responsável")
        self.setGeometry(100, 100, 400, 300)  # Ajuste o tamanho conforme necessário
        self.setStyleSheet("background-color: #f66370;")
        layout = QFormLayout()

        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText("Digite o nome")

        self.matricula_input = QLineEdit()
        self.matricula_input.setPlaceholderText("Digite a matrícula")
        matricula_validator = QIntValidator()
        self.matricula_input.setValidator(matricula_validator)

        self.setor_input = QLineEdit()
        self.setor_input.setPlaceholderText("Digite o setor")

        self.telefone_input = QLineEdit()
        self.telefone_input.setPlaceholderText("Digite o telefone/ramal")
        self.telefone_input.textEdited.connect(self.aplicar_mascara_telefone)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Digite o email")

        layout.addRow("Nome:", self.nome_input)
        layout.addRow("Matrícula:", self.matricula_input)
        layout.addRow("Telefone/Ramal:", self.telefone_input)
        layout.addRow("Email:", self.email_input)
        layout.addRow("Setor:", self.setor_input)

        self.register_button = QPushButton("Cadastrar")
        self.register_button.setStyleSheet("background-color: #007BFF; color: white;")
        self.register_button.clicked.connect(self.register_new_responsavel)

        layout.addRow(self.register_button)

        self.setLayout(layout)

        # Estilize o formulário
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QLabel {
                font-size: 18px;
                color: #000000;
                margin-bottom: 5px;
            }
            QLineEdit, QPushButton {
                font-size: 16px;
                padding: 10px;
                border: 2px solid #ccc;
                border-radius: 5px;
                background-color: #ffffff;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)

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
        
    def check_existing_responsavel(self, nome, matricula):
        existing_responsavel = self.session.query(Responsavel).filter(
            or_(Responsavel.nome == nome, Responsavel.matricula == matricula)
        ).first()
        return existing_responsavel
    
    def aplicar_mascara_telefone(self):
        texto = self.telefone_input.text()
        if re.match(r'^\(\d{2}\) \d{4,5}-\d{4}$|^\(\d{2}\) \d{4}-\d{4}$', texto):
            return  # Telefone já possui máscara
        texto = re.sub(r'\D', '', texto)  # Remover caracteres não numéricos
        if len(texto) == 10:
            self.telefone_input.setText(f'({texto[:2]}) {texto[2:6]}-{texto[6:10]}')
        elif len(texto) == 11:
            self.telefone_input.setText(f'({texto[:2]}) {texto[2:7]}-{texto[7:11]}')

    def register_new_responsavel(self):
        nome = self.nome_input.text()
        matricula = self.matricula_input.text()
        telefone = self.telefone_input.text()
        email = self.email_input.text()
        setor = self.setor_input.text()

        existing_responsavel = self.check_existing_responsavel(nome, matricula)

        if existing_responsavel:
            QMessageBox.warning(self, "Aviso", f"Um responsável com matrícula '{matricula}' já está cadastrado no sistema.")
            return
        
        if nome and matricula and telefone and setor:
            try:
                responsavel = Responsavel(
                    nome=nome, matricula=matricula, 
                    telefone=telefone, email=email, setor=setor
                )

                self.session.add(responsavel)
                self.session.commit()

                QMessageBox.information(self, "Sucesso", "Responsável cadastrado com sucesso.")

                self.nome_input.clear()
                self.matricula_input.clear()
                self.telefone_input.clear()
                self.email_input.clear()
                self.setor_input.clear()
                self.accept()

            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Ocorreu um erro: {e}")
        else:
            QMessageBox.critical(self, "Erro", "Preencha os campos obrigatorios antes de cadastrar.")


    def closeEvent(self, event):
        resposta = QMessageBox.question(
            self, 
            "Confirmação", 
            "Você tem certeza de que deseja fechar a janela?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resposta == QMessageBox.Yes:
            event.accept()  # Fecha a janela
        else:
            event.ignore()  # Ignora o evento de fechamento

class ResponsaveisCadastrados(QtWidgets.QWidget):
    def __init__(self, parent, session):
        super().__init__()
        self.parent = parent
        self.session = session
        self.details_dialog = None

        layout = QVBoxLayout()

        self.setWindowTitle("Street On Fire - Responsáveis Cadastrados")
        self.setGeometry(100, 100, 800, 600)  # Ajuste as dimensões conforme necessário

        # Adicione os elementos de pesquisa à interface de usuário na guia de saídas
        search_layout = QHBoxLayout()
        self.search_line_edit = QLineEdit()
        self.search_line_edit.setPlaceholderText("Pesquisar por nome, matricula ou setor.")
        self.search_button = QPushButton("Pesquisar / Carregar")
        self.search_button.clicked.connect(self.pesquisa_responsaveis_por_nome)

        # Conecte o sinal textChanged ao método de pesquisa
        self.search_line_edit.textChanged.connect(self.pesquisa_responsaveis_por_nome)

        search_layout.addWidget(self.search_line_edit)
        search_layout.addWidget(self.search_button)
        layout.addLayout(search_layout)

        # Adicione um espaço em branco entre o botão de pesquisa e a tabela
        spacer_middle = QSpacerItem(40, 10, QSizePolicy.Minimum, QSizePolicy.Fixed)
        layout.addItem(spacer_middle)

        self.responsaveis_table = QTableWidget()
        self.responsaveis_table.setColumnCount(5)
        self.responsaveis_table.setHorizontalHeaderLabels(["Nome", "Telefone/Ramal", "Email", "Matrícula", "Setor"])
        self.responsaveis_table.itemClicked.connect(self.mostra_detalhes_responsavel)

        table_size_policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.responsaveis_table.setSizePolicy(table_size_policy)

        self.responsaveis_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.responsaveis_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.responsaveis_table.setSelectionMode(QTableWidget.SingleSelection)
        self.responsaveis_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Estilize a tabela de extintores usando CSS
        table_style = """
            QTableWidget {
                background-color: #fff;
                border: 1px solid #ddd;
                border-radius: 10px;
            }

            QTableWidget::item {
                font-size: 14px;
            }

            QTableWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }
            QTableWidget QHeaderView::section:horizontal {
                background-color: #0078d4;
                color: white;
                font-size: 16px;
                border: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QTableWidget::item:alternate {
                background-color: #f7f7f7;
            }
        """
        self.responsaveis_table.setStyleSheet(table_style)

        layout.addWidget(self.responsaveis_table)

        self.atualiza_tabela_responsaveis()
        self.aplicar_estilo_tabela(self.responsaveis_table)

        self.setLayout(layout)

    # Função que mostra detalhes do Responsável
    def mostra_detalhes_responsavel(self, item):
        row = item.row()  # Obtém o número da linha do item clicado
        responsavel_nome = self.responsaveis_table.item(row, 0).text()  # Acessa a coluna 0 para obter o nome do Responsável

        # Recupere os detalhes do Responsável com base no nome
        responsavel = self.session.query(Responsavel).filter_by(nome=responsavel_nome).first()

        if responsavel:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesResponsavel(responsavel, self.session, self)
            self.details_dialog.setWindowTitle("Street On Fire - Detalhes do Responsável")
            self.details_dialog.exec_()

    # Função que atualiza a tabela de Responsáveis
    def atualiza_tabela_responsaveis(self):
        if self.responsaveis_table is not None:
            self.responsaveis_table.clearContents()
            responsaveis = self.session.query(Responsavel).all()

            self.responsaveis_table.setRowCount(len(responsaveis))
            for row, responsavel in enumerate(responsaveis):
                self.responsaveis_table.setItem(row, 0, QTableWidgetItem(responsavel.nome if responsavel.nome else "N/A"))
                self.responsaveis_table.setItem(row, 1, QTableWidgetItem(responsavel.telefone if responsavel.telefone else "N/A"))
                self.responsaveis_table.setItem(row, 2, QTableWidgetItem(responsavel.email if responsavel.email else "N/A"))
                self.responsaveis_table.setItem(row, 3, QTableWidgetItem(responsavel.matricula if responsavel.matricula else "N/A"))
                self.responsaveis_table.setItem(row, 4, QTableWidgetItem(responsavel.setor if responsavel.setor else "N/A"))

            # Aplicar estilo após preencher a tabela
            self.aplicar_estilo_tabela(self.responsaveis_table)

    def pesquisa_responsaveis_por_nome(self):
        termo_pesquisa = self.search_line_edit.text().strip()
        if termo_pesquisa:
            responsaveis = self.session.query(Responsavel).filter(
                or_(
                    Responsavel.nome.ilike(f'%{termo_pesquisa}%'),
                    Responsavel.matricula.ilike(f'%{termo_pesquisa}%'),
                    Responsavel.setor.ilike(f'%{termo_pesquisa}%')
                )
            ).all()
        else:
            responsaveis = self.session.query(Responsavel).all()

        # Limpe a tabela antes de adicionar os novos dados
        self.responsaveis_table.setRowCount(0)

        # Adicione os resultados da pesquisa à tabela
        for row, responsavel in enumerate(responsaveis):
            self.responsaveis_table.insertRow(row)
            self.responsaveis_table.setItem(row, 0, QTableWidgetItem(responsavel.nome if responsavel.nome else "N/A"))
            self.responsaveis_table.setItem(row, 1, QTableWidgetItem(responsavel.telefone if responsavel.telefone else "N/A"))
            self.responsaveis_table.setItem(row, 2, QTableWidgetItem(responsavel.email if responsavel.email else "N/A"))
            self.responsaveis_table.setItem(row, 3, QTableWidgetItem(responsavel.matricula if responsavel.matricula else "N/A"))
            self.responsaveis_table.setItem(row, 4, QTableWidgetItem(responsavel.setor if responsavel.setor else "N/A"))

        # Aplicar estilo à tabela, se necessário
        self.aplicar_estilo_tabela(self.responsaveis_table)

    # Função para estilizar as linhas da tabela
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

class DetalhesResponsavel(QDialog):
    responsavel_editado = pyqtSignal(str)

    def __init__(self, responsavel, session, main_window,  parent=None):
        super().__init__(parent)
        self.responsavel = responsavel
        self.session = session 
        self.main_window = main_window

        layout = QVBoxLayout()

        tab_widget = QTabWidget()

        details_widget = QWidget()
        details_layout = QVBoxLayout()
        self.setStyleSheet("background-color: #f66370;")
        nome_label = QLabel(f"Nome: {responsavel.nome}")
        matricula_label = QLabel(f"Matrícula: {responsavel.matricula}")
        telefone_label = QLabel(f"Telefone/Ramal: {responsavel.telefone}")
        email_label = QLabel(f"Email: {responsavel.email}")       
        setor_label = QLabel(f"Setor: {responsavel.setor}")
        # Adicione mais informações do Responsável conforme necessário

        details_layout.addWidget(nome_label)
        details_layout.addWidget(matricula_label)
        details_layout.addWidget(telefone_label)
        details_layout.addWidget(email_label)
        details_layout.addWidget(setor_label)
        # Adicione mais widgets para outras informações do Responsável

        details_widget.setLayout(details_layout)

        tab_widget.addTab(details_widget, "Detalhes do Responsavel")
        layout.addWidget(tab_widget)

        # Primeiro crie o layout de botões
        button_layout = QHBoxLayout()

        # Adicione os botões ao layout de botões
        edit_button = QPushButton("Editar")
        edit_button.clicked.connect(self.edita_responsavel)
        button_layout.addWidget(edit_button)

        del_button = QPushButton("Apagar")
        del_button.clicked.connect(self.apaga_responsavel)
        button_layout.addWidget(del_button)

        # Agora, adicione o layout de botões ao layout principal
        layout.addLayout(button_layout)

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
        
    def edita_responsavel(self):
        responsavel = self.session.query(Responsavel).filter_by(nome=self.responsavel.nome).first()

        if responsavel:
            edit_dialog = EditarResponsavel(self.session, responsavel, self.main_window, parent=self)
            edit_dialog.setWindowTitle("Street On Fire - Edição de Responsável")
            edit_dialog.responsavel_editado.connect(self.handle_responsavel_editado)

            result = edit_dialog.exec_()

            if result == QDialog.Accepted:
                self.accept()

    def handle_responsavel_editado(self, nome):
        self.responsavel_editado.emit(nome)

    def apaga_responsavel(self):
        confirmacao = QMessageBox.question(
            self, "Confirmação", "Tem certeza de que deseja apagar o Responsável?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmacao == QMessageBox.Yes:
            responsavel = self.session.query(Responsavel).filter_by(nome=self.responsavel.nome).first()

            if responsavel:
                self.session.delete(responsavel)

                self.session.commit()

                self.responsavel_editado.emit(self.responsavel.nome)

                QMessageBox.information(self, "Sucesso", "Registro excluído com sucesso.")
                self.accept()  # Feche a janela após a exclusão

class EditarResponsavel(QDialog):
    responsavel_editado = pyqtSignal(str)

    def __init__(self, session, responsavel, main_window, parent=None):
        super().__init__(parent)
        self.session = session
        self.responsavel = responsavel
        self.main_window = main_window
        self.setGeometry(100, 100, 400, 300)  # Ajuste o tamanho conforme necessário
        
        layout = QFormLayout()

        self.novo_nome_input = QLineEdit()
        self.novo_nome_input.setText(self.responsavel.nome)
        self.novo_nome_input.setPlaceholderText("Novo Nome")
        layout.addRow("Novo Nome:", self.novo_nome_input)

        self.matricula_input = QLineEdit()
        self.matricula_input.setText(self.responsavel.matricula)
        self.matricula_input.setPlaceholderText("Matrícula")
        layout.addRow("Matrícula:", self.matricula_input)
        self.matricula_input.setValidator(QIntValidator(self))

        self.telefone_input = QLineEdit()
        self.telefone_input.setText(self.responsavel.telefone)
        self.telefone_input.setPlaceholderText("Telefone/Ramal")
        layout.addRow("Telefone/Ramal:", self.telefone_input)

        self.email_input = QLineEdit()
        self.email_input.setText(self.responsavel.email)
        self.email_input.setPlaceholderText("Email")
        layout.addRow("Email:", self.email_input)

        self.setor_input = QLineEdit()
        self.setor_input.setText(self.responsavel.setor)
        self.setor_input.setPlaceholderText("Setor")
        layout.addRow("Setor:", self.setor_input)

        self.telefone_input.textEdited.connect(self.aplicar_mascara_telefone)

        salvar_button = QPushButton("Salvar")
        salvar_button.clicked.connect(self.salvar_edicao)

        cancelar_button = QPushButton("Cancelar")
        cancelar_button.clicked.connect(self.close)

        button_layout = QHBoxLayout()
        button_layout.addWidget(salvar_button)
        button_layout.addWidget(cancelar_button)

        layout.addRow(button_layout)

        self.setLayout(layout)

    def salvar_edicao(self):
        novo_nome = self.novo_nome_input.text().strip()
        nova_matricula = self.matricula_input.text().strip()
        novo_telefone = self.telefone_input.text().strip()
        novo_email = self.email_input.text().strip()
        novo_setor = self.setor_input.text().strip()

        if novo_nome and nova_matricula and novo_email and novo_telefone and novo_setor:

            # Verificar quais campos foram alterados
            log_message = "Campos alterados:\n"
            if novo_nome != self.responsavel.nome:
                log_message += f"Nome Antigo: {self.responsavel.nome} --> {novo_nome}\n"
                self.responsavel.nome = novo_nome

            if nova_matricula != self.responsavel.matricula:
                log_message += f"Matrícula Antiga: {self.responsavel.matricula} --> {nova_matricula}\n"
                self.responsavel.matricula = nova_matricula

            if novo_telefone != self.responsavel.telefone:
                log_message += f"Telefone Antigo: {self.responsavel.telefone} --> {novo_telefone}\n"
                self.responsavel.telefone = novo_telefone

            if novo_email != self.responsavel.email:
                log_message += f"Email Antigo: {self.responsavel.email} --> {novo_email}\n"
                self.responsavel.email = novo_email

            if novo_setor != self.responsavel.setor:
                log_message += f"Setor Antigo: {self.responsavel.setor} --> {novo_setor}\n"
                self.responsavel.setor = novo_setor

            self.session.commit()

            self.responsavel_editado.emit(self.responsavel.nome)

            QMessageBox.information(self, "Sucesso", "Registro editado com sucesso.")
            self.accept()
        else:
            QMessageBox.warning(self, "Aviso", "Nenhum campo pode estar em branco.")
            
    def aplicar_mascara_telefone(self):
        texto = self.telefone_input.text()
        if re.match(r'^\(\d{2}\) \d{4,5}-\d{4}$|^\(\d{2}\) \d{4}-\d{4}$', texto):
            return  # Telefone já possui máscara
        texto = re.sub(r'\D', '', texto)  # Remover caracteres não numéricos
        if len(texto) == 10:
            self.telefone_input.setText(f'({texto[:2]}) {texto[2:6]}-{texto[6:10]}')
        elif len(texto) == 11:
            self.telefone_input.setText(f'({texto[:2]}) {texto[2:7]}-{texto[7:11]}')