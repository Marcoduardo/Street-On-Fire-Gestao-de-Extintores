from datetime import datetime
from Classes.Classes_Modelos import Extintor, Registro
from Classes.Classes_Selecao import SelecaoLocais, DetalhesChecklistSelecao
from sqlalchemy.sql import or_
import random, barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
from PyQt5.QtCore import Qt, QDate
from PyQt5 import QtWidgets
from PyQt5.QtGui import QColor, QIntValidator, QPixmap, QFont
from PyQt5.QtWidgets import (
    QDialog, QLabel, QPushButton, QComboBox,  QLineEdit, QDateEdit,
    QFormLayout, QMessageBox, QVBoxLayout, QHBoxLayout, QHeaderView, 
    QWidget, QSpacerItem, QSizePolicy, QTableWidget, QTableWidgetItem,QTabWidget,
)

class CadastroExtintor(QDialog):
    def __init__(self, parent, session):
        super().__init__()

        self.parent = parent
        self.session = session

        self.setWindowTitle("Street On Fire - Cadastro de Extintor")
        self.setStyleSheet("background-color: #f66370;")
        self.localizacao_cadastro_label = QLabel("Localização/Setor do Extintor:")
        self.localizacao_cadastro_input = QLineEdit()
        self.localizacao_cadastro_input.setReadOnly(True)
        self.localizacao_cadastro_input.setPlaceholderText("Clique e Selecione a Localização ou Setor.")

        self.tipo_cadastro_label = QLabel("Tipo do Extintor:")
        self.tipo_combobox = QComboBox()
        tipos = [
            "Selecione o Tipo",
            "Classe A - Aparas de papel e madeira",
            "Classe B - Líquidos inflamáveis",
            "Classe C - Equipamentos elétricos",
            "Classe D - Metais combustíveis",
            "Classe K - Óleos e gorduras",
            "Classe ABC - Múltiplos tipos de fogo",
            "Classe AB - Sólidos e líquidos inflamáveis",
        ]
        self.tipo_combobox.addItems(tipos)

        self.codigo_barras_label = QLabel("Código de Barras:")
        self.codigo_barras_input = QLineEdit()
        self.codigo_barras_input.setPlaceholderText("Digite o código de barras, ou gere um novo.")
        self.codigo_barras_button = QPushButton("+")
        self.codigo_barras_button.setStyleSheet("font-size: 16px; padding: 5px;")

        self.peso_label = QLabel("Peso (kg) do Extintor:")
        self.peso_input = QLineEdit()
        self.peso_input.setPlaceholderText("Digite o peso em kg.")
        self.peso_input.setValidator(QIntValidator())

        self.pressao_label = QLabel("Pressão (bar) do Extintor:")
        self.pressao_input = QLineEdit()
        self.pressao_input.setPlaceholderText("Digite a pressão em (bar) atual.")
        self.pressao_input.setValidator(QIntValidator())

        self.fabricacao_label = QLabel("Data de Fabricação do Extintor:")
        self.fabricacao_date = QDateEdit()
        self.fabricacao_date.setDisplayFormat("dd/MM/yyyy")
        self.fabricacao_date.setDate(QDate.currentDate())

        self.validade_label = QLabel("Data de Validade do Extintor:")
        self.validade_date = QDateEdit()
        self.validade_date.setDisplayFormat("dd/MM/yyyy")
        self.validade_date.setDate(QDate.currentDate())

        self.status_label = QLabel("Status do Extintor:")
        self.status_combobox = QComboBox()
        status = [
            "Selecione o Status",
            "Extintor - Ativo",
            "Extintor - Em Manutenção",
            "Extintor - Descartado",
            "Extintor - Vazio",
        ]
        self.status_combobox.addItems(status)

        self.cadastrar_button = QPushButton("Cadastrar Extintor")
        self.cadastrar_button.setStyleSheet("background-color: #007BFF; color: white;")
        self.cadastrar_button.clicked.connect(self.cadastrar_extintor)

        self.codigo_barras_button.clicked.connect(self.gerar_codigo_barras)
        self.localizacao_cadastro_input.mousePressEvent = self.mostra_opcoes_locais

        # Organize os campos em um layout de formulário
        form_layout = QFormLayout()
        form_layout.addRow(self.localizacao_cadastro_label, self.localizacao_cadastro_input)
        form_layout.addRow(self.tipo_cadastro_label, self.tipo_combobox)

        # Layout para o campo de código de barras e botão
        codigo_barras_layout = QHBoxLayout()
        codigo_barras_layout.addWidget(self.codigo_barras_input)
        codigo_barras_layout.addWidget(self.codigo_barras_button)

        form_layout.addRow(self.codigo_barras_label, codigo_barras_layout)
        form_layout.addRow(self.peso_label, self.peso_input)
        form_layout.addRow(self.pressao_label, self.pressao_input)
        form_layout.addRow(self.fabricacao_label, self.fabricacao_date)
        form_layout.addRow(self.validade_label, self.validade_date)
        form_layout.addRow(self.status_label, self.status_combobox)

        # Layout para os botões
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.cadastrar_button)

        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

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
            QLineEdit, QComboBox, QDateEdit {
                font-size: 16px;
                padding: 10px;
                border: 2px solid #ccc;
                border-radius: 5px;
                background-color: #ffffff;
            }
            QPushButton {
                font-size: 16px;
                padding: 10px;
                border: 2px solid #007BFF;
                border-radius: 5px;
                background-color: #007BFF;
                color: white;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)

    def mostra_opcoes_locais(self, event):
        selected_local = SelecaoLocais(self.session)
        result = selected_local.exec_()

        if result == QDialog.Accepted:
            selected_local = selected_local.selected_local
            if selected_local:
                self.localizacao_cadastro_input.setText(selected_local)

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

    def gerar_codigo_barras(self):
        # Gere um código de barras único
        codigo_barras = self.gerar_codigo_barras_unico()

        # Preencha o campo de código de barras com o valor gerado
        self.codigo_barras_input.setText(codigo_barras)

    def gerar_codigo_barras_unico(self):
        # Gere a data no formato 'ano.mes.dia'
        data_atual = datetime.now()
        data_formatada = data_atual.strftime('%Y')

        # Gere 3 números aleatórios no intervalo de 100 a 999
        numeros_aleatorios = [str(random.randint(100, 999)) for _ in range(3)]

        # Combine a data e os números aleatórios para criar o código de barras
        codigo_barras = f"{data_formatada}{''.join(numeros_aleatorios)}"

        return codigo_barras
    
    def cadastrar_extintor(self):
        localizacao = self.localizacao_cadastro_input.text()
        tipo = self.tipo_combobox.currentText()
        fabricacao = self.fabricacao_date.date().toPyDate()
        peso = self.peso_input.text()
        pressao = self.pressao_input.text()
        validade = self.validade_date.date().toPyDate()
        status = self.status_combobox.currentText()
        codigo_barras = self.codigo_barras_input.text()

        # Verifique se os campos obrigatórios estão preenchidos e se os campos numéricos são válidos
        if localizacao and tipo and peso and pressao and fabricacao and validade and status:
            try:
                # Gere um código de barras único se o campo estiver vazio
                if not codigo_barras:
                    codigo_barras = self.gerar_codigo_barras_unico()

                # Verifique o código de barras antes de cadastrar o extintor
                if not self.verifica_codigo_barras(codigo_barras):
                    extintor = Extintor(
                        localizacao=localizacao, tipo=tipo,
                        data_fabricacao=fabricacao, peso=peso, pressao=pressao,
                        data_validade=validade, status=status, codigo_barras=codigo_barras
                    )
                    self.session.add(extintor)
                    self.session.commit()

                    QMessageBox.information(self.parent, "Sucesso", "Extintor cadastrado com sucesso! Código gerado automaticamente: " + str(extintor.id))

                    self.localizacao_cadastro_input.clear()
                    self.codigo_barras_input.clear()
                    self.tipo_combobox.setCurrentIndex(0)
                    self.status_combobox.setCurrentIndex(0)
                    self.peso_input.clear()
                    self.pressao_input.clear()

                    current_date = datetime.now().date()
                    self.fabricacao_date.setDate(current_date)
                    self.validade_date.setDate(current_date)

                    self.accept()

                else:
                    QMessageBox.critical(self.parent, "Erro", "O código de barras já existe, gere um novo!.")
            except Exception as e:
                QMessageBox.critical(self.parent, "Erro", f"Ocorreu um erro: {e}")
        else:
            QMessageBox.critical(self.parent, "Erro", "Preencha todos os campos antes de cadastrar.")
    
    def load_extintores(self):
        return self.session.query(Extintor).all()
    
    def verifica_codigo_barras(self, codigo_barras):

        if self.session.query(Extintor).filter_by(codigo_barras=codigo_barras).first():
            return True
        else:
            
            return False
        
class ExtintoresCadastrados(QtWidgets.QWidget):
    def __init__(self, parent, session):
        super().__init__()
        self.parent = parent
        self.session = session
        self.details_dialog = None

        layout = QVBoxLayout() 

        self.setWindowTitle("Street On Fire - Extintores Cadastrados")
        self.setGeometry(100, 100, 800, 600)

        # Adicione os elementos de pesquisa à interface de usuário na guia de saídas
        search_layout = QHBoxLayout()
        self.search_line_edit = QLineEdit()
        self.search_line_edit.setPlaceholderText("Pesquisar por Tipo, Localização, Codigo de barras ou Status")
        self.search_button = QPushButton("Pesquisar / Carregar")
        self.search_button.clicked.connect(self.pesquisa_extintores_por_campos)

        # Conecte o sinal textChanged ao método de pesquisa
        self.search_line_edit.textChanged.connect(self.pesquisa_extintores_por_campos)
        
        search_layout.addWidget(self.search_line_edit)
        search_layout.addWidget(self.search_button)
        layout.addLayout(search_layout)

        # Adicione um espaço em branco entre o botão de pesquisa e a tabela
        spacer_middle = QSpacerItem(40, 10, QSizePolicy.Minimum, QSizePolicy.Fixed)
        layout.addItem(spacer_middle)

        self.extintor_table = QTableWidget()
        self.extintor_table.setColumnCount(8)  # Ajuste o número de colunas para 8
        self.extintor_table.setHorizontalHeaderLabels(["ID Extintor", "Tipo", "Localização", "Status", "Data Fabricação", "Data Validade", "Peso", "Pressão"])
        self.extintor_table.itemClicked.connect(self.mostra_detalhes_extintor)

        table_size_policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.extintor_table.setSizePolicy(table_size_policy)

        self.extintor_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.extintor_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.extintor_table.setSelectionMode(QTableWidget.SingleSelection)
        self.extintor_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Estilize a tabela de extintores usando CSS
        table_style = """
            QTableWidget {
                background-color: #fff;  /* Cor de fundo branca */
                border: 1px solid #ddd;
                border-radius: 10px;  /* Borda arredondada */
            }

            QTableWidget QHeaderView::section:horizontal {
                background-color: #0078d4;
                color: white;
                font-size: 16px;
                border: none;
                border-top-left-radius: 10px;  /* Borda arredondada no canto superior esquerdo */
                border-top-right-radius: 10px;  /* Borda arredondada no canto superior direito */
            }

            QTableWidget::item {
                font-size: 14px;
            }

            QTableWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }

            QTableWidget::item:alternate {
                background-color: #f7f7f7;  /* Cor de fundo alternada para linhas */
            }
        """
        self.extintor_table.setStyleSheet(table_style)

        layout.addWidget(self.extintor_table)

        self.atualiza_tabela_extintores()
        self.aplicar_estilo_tabela(self.extintor_table)

        self.setLayout(layout)

    def pesquisa_extintores_por_campos(self):
        termo_pesquisa = self.search_line_edit.text()
        extintores = self.session.query(Extintor).filter(
            or_(
                Extintor.id.ilike(f'%{termo_pesquisa}%'),
                Extintor.tipo.ilike(f'%{termo_pesquisa}%'),
                Extintor.codigo_barras.ilike(f'%{termo_pesquisa}%'),
                Extintor.localizacao.ilike(f'%{termo_pesquisa}%'),
                Extintor.status.ilike(f'%{termo_pesquisa}%'),
            )
        ).all()

        self.extintor_table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.extintor_table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.extintor_table.setItem(row, 1, QTableWidgetItem(extintor.tipo))
            self.extintor_table.setItem(row, 2, QTableWidgetItem(extintor.localizacao))
            self.extintor_table.setItem(row, 3, QTableWidgetItem(extintor.status))
            self.extintor_table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d/%m/%Y')))
            self.extintor_table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d/%m/%Y')))
            self.extintor_table.setItem(row, 6, QTableWidgetItem(f"{extintor.peso} kg"))
            self.extintor_table.setItem(row, 7, QTableWidgetItem(f"{extintor.pressao} psi"))

        self.aplicar_estilo_tabela(self.extintor_table)

    def atualiza_tabela_extintores(self):
        extintores = self.session.query(Extintor).all()
        self.extintor_table.setRowCount(len(extintores))

        for row, extintor in enumerate(extintores):
            self.extintor_table.setItem(row, 0, QTableWidgetItem(str(extintor.id)))
            self.extintor_table.setItem(row, 1, QTableWidgetItem(extintor.tipo))
            self.extintor_table.setItem(row, 2, QTableWidgetItem(extintor.localizacao))
            self.extintor_table.setItem(row, 3, QTableWidgetItem(extintor.status))
            self.extintor_table.setItem(row, 4, QTableWidgetItem(extintor.data_fabricacao.strftime('%d/%m/%Y')))
            self.extintor_table.setItem(row, 5, QTableWidgetItem(extintor.data_validade.strftime('%d/%m/%Y')))
            self.extintor_table.setItem(row, 6, QTableWidgetItem(f"{extintor.peso} kg"))
            self.extintor_table.setItem(row, 7, QTableWidgetItem(f"{extintor.pressao} psi"))

        self.aplicar_estilo_tabela(self.extintor_table)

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

    def mostra_detalhes_extintor(self, item):
        row = item.row()
        extintor_id = self.extintor_table.item(row, 0).text()
        extintor = self.session.query(Extintor).filter_by(id=extintor_id).first()

        if extintor:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesExtintor(extintor, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Street On Fire - Detalhes do Extintor")
            self.details_dialog.exec_()

class DetalhesExtintor(QDialog):
    def __init__(self, extintor, session, main_window, parent=None):
        super().__init__(parent)
        self.extintor = extintor
        self.session = session
        self.main_window = main_window

        self.details_dialog = None
        self.setStyleSheet("background-color: #f66370;")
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

        # Adicione as novas labels para "Data da Última Manutenção" e "Data da Próxima Manutenção"
        ultima_manutencao_text = extintor.data_ultima_manutencao.strftime('%d/%m/%Y') if extintor.data_ultima_manutencao is not None else "N/A"
        proxima_manutencao_text = extintor.data_proxima_manutencao.strftime('%d/%m/%Y') if extintor.data_proxima_manutencao is not None else "N/A"

        ultima_manutencao_label = QLabel(f"Data da Última Manutenção: {ultima_manutencao_text}")
        proxima_manutencao_label = QLabel(f"Data da Próxima Manutenção: {proxima_manutencao_text}")

        # Adicione as novas labels ao layout
        details_layout.addWidget(ultima_manutencao_label)
        details_layout.addWidget(proxima_manutencao_label)

        details_widget.setLayout(details_layout)

        tab_widget.addTab(details_widget, "Detalhes do Extintor")

        layout.addWidget(tab_widget)

        # Após a criação da aba "Detalhes do Extintor"
        self.historico_widget = QWidget()
        self.historico_layout = QVBoxLayout()

        # Crie uma tabela para listar o histórico de manutenção
        self.historico_table = QTableWidget()
        self.historico_table.setColumnCount(5)  # Defina o número de colunas conforme necessário

        # Defina os cabeçalhos da tabela
        self.historico_table.setHorizontalHeaderLabels(["ID", "Data Manutenção", "Data Validade", "Responsável", "Tipo"])

        # Defina o redimensionamento das colunas para que elas se ajustem ao conteúdo
        self.historico_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.historico_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)  # Coluna de Observações
        self.historico_table.horizontalHeader().setStretchLastSection(True)

        self.historico_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.historico_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.historico_table.setSelectionMode(QTableWidget.SingleSelection)

        self.historico_table.itemClicked.connect(self.mostra_detalhes_extintor)

        # Carregue os registros de manutenção relacionados a este extintor
        registros_manutencao = self.session.query(Registro).filter(Registro.extintor_id == str(self.extintor.id)).all()

        # Adicione os registros à tabela
        self.historico_table.setRowCount(len(registros_manutencao))
        for index, registro in enumerate(registros_manutencao):
            self.historico_table.setItem(index, 0, QTableWidgetItem(str(registro.id)))
            self.historico_table.setItem(index, 1, QTableWidgetItem(registro.data_manutencao.strftime('%d/%m/%Y')))   
            self.historico_table.setItem(index, 2, QTableWidgetItem(registro.validade_manutencao.strftime('%d/%m/%Y')))
            self.historico_table.setItem(index, 3, QTableWidgetItem(registro.responsavel))
            self.historico_table.setItem(index, 4, QTableWidgetItem(registro.tipo))

        # Estilize a tabela de extintores usando CSS
        table_style = """
            QTableWidget {
                background-color: #fff;  /* Cor de fundo branca */
                border: 1px solid #ddd;
                border-radius: 10px;  /* Borda arredondada */
            }

            QTableWidget QHeaderView::section:horizontal {
                background-color: #0078d4;
                color: white;
                font-size: 16px;
                border: none;
                border-top-left-radius: 10px;  /* Borda arredondada no canto superior esquerdo */
                border-top-right-radius: 10px;  /* Borda arredondada no canto superior direito */
            }

            QTableWidget::item {
                font-size: 14px;
            }

            QTableWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }

            QTableWidget::item:alternate {
                background-color: #f7f7f7;  /* Cor de fundo alternada para linhas */
            }
        """
        self.historico_table.setStyleSheet(table_style)

        self.historico_layout.addWidget(self.historico_table)
        self.historico_widget.setLayout(self.historico_layout)

        # Adicione a aba "Histórico de Manutenção" ao QTabWidget
        tab_widget.addTab(self.historico_widget, "Histórico de Manutenção")

        # Primeiro crie o layout de botões
        button_layout = QHBoxLayout()

        alterar_status_button = QPushButton("Alterar Status Extintor")
        alterar_status_button.clicked.connect(self.open_status_change_dialog)
        button_layout.addWidget(alterar_status_button)

        gerar_etiqueta_button = QPushButton("Gerar Etiqueta")
        gerar_etiqueta_button.clicked.connect(self.gerar_etiqueta)
        button_layout.addWidget(gerar_etiqueta_button)

        # Adicione os botões ao layout de botões
        edit_button = QPushButton("Editar Extintor")
        edit_button.clicked.connect(self.edita_extintor)
        button_layout.addWidget(edit_button)

        del_button = QPushButton("Apagar Extintor")
        del_button.clicked.connect(self.apaga_extintor)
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

    def mostra_detalhes_extintor(self, item):
        row = item.row()
        id = self.historico_table.item(row, 0).text()
        registro = self.session.query(Registro).filter_by(id=id).first()

        if registro:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesChecklistSelecao(registro, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Street On Fire - Detalhes do Extintor")
            self.details_dialog.exec_()

    def gerar_etiqueta(self):
        # Gere o código de barras usando a biblioteca 'python-barcode'
        codigo_barras = self.extintor.codigo_barras
        if codigo_barras:
            code = barcode.get('code128', codigo_barras, writer=ImageWriter())
            etiqueta_imagem = code.render()

            # Redimensione a imagem do código de barras
            etiqueta_imagem = etiqueta_imagem.resize((400, 200))

            # Crie uma nova imagem para a etiqueta
            etiqueta_imagem_pillow = Image.new('RGBA', (500, 300), (255, 255, 255, 255))

            # Crie um objeto de desenho para adicionar texto à imagem
            draw = ImageDraw.Draw(etiqueta_imagem_pillow)

            # Cores para o texto
            text_color = (0, 0, 0)  # Preto

            # Adicione o código de barras à imagem
            etiqueta_imagem_pillow.paste(etiqueta_imagem, (50, 100))

            # Informações que você deseja adicionar à etiqueta
            id_extintor = self.extintor.id
            tipo_extintor = self.extintor.tipo
            localizacao_extintor = self.extintor.localizacao

            # Defina a posição para o texto
            text_position = (50, 50)  # Ajuste a posição conforme necessário

            # Adicione o texto à imagem com uma fonte menor
            font = ImageFont.truetype("arial.ttf", 12)  # Reduza o tamanho da fonte
            draw.text(text_position, f"ID: {id_extintor} - Tipo: {tipo_extintor} - Localização: {localizacao_extintor}", fill=text_color, font=font)

            # Salve a imagem resultante
            file_extension = "png"
            file_name = f"{self.extintor.id} - {self.extintor.localizacao} - {self.extintor.tipo}.{file_extension}"
            etiqueta_imagem_pillow.save(file_name)

            # Crie um QLabel para exibir a etiqueta
            etiqueta_label = QLabel()
            etiqueta_pixmap = QPixmap(file_name)
            etiqueta_label.setPixmap(etiqueta_pixmap)
            etiqueta_label.setAlignment(Qt.AlignCenter)

            # Crie um diálogo para exibir a etiqueta
            etiqueta_dialog = QDialog()
            etiqueta_layout = QVBoxLayout()
            etiqueta_layout.addWidget(etiqueta_label)
            etiqueta_dialog.setLayout(etiqueta_layout)
            etiqueta_dialog.setWindowTitle("Etiqueta do Extintor")

            # Exiba o diálogo para o usuário
            etiqueta_dialog.exec_()

    def open_status_change_dialog(self):
        status_change_dialog = StatusChangeDialog(self.extintor, self.session, self)
        result = status_change_dialog.exec_()
        if result == QDialog.Accepted:
            self.accept()

    def edita_extintor(self):
        extintor = self.session.query(Extintor).filter_by(id=self.extintor.id).first()

        if extintor:
            edit_dialog = EditarExtintor(self.session, extintor, parent=self)
            edit_dialog.setWindowTitle("Street On Fire - Edição de Extintor")

            result = edit_dialog.exec_()

            if result == QDialog.Accepted:
                self.accept()
                
    def apaga_extintor(self):
        confirmacao = QMessageBox.question(
            self, "Confirmação", "Tem certeza de que deseja apagar o Extintor?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmacao == QMessageBox.Yes:
            extintor = self.session.query(Extintor).filter_by(id=self.extintor.id).first()

            if extintor:
                self.session.delete(extintor)

                self.session.commit()

                QMessageBox.information(self, "Sucesso", "Extintor excluído com sucesso.")
                self.accept()

class EditarExtintor(QDialog):

    def __init__(self, session, extintor, parent=None):
        super().__init__(parent)
        self.session = session
        self.extintor = extintor
        self.setGeometry(100, 100, 600, 400)

        layout = QFormLayout()

        self.localizacao_input = QLineEdit()
        self.localizacao_input.setText(self.extintor.localizacao)
        self.localizacao_input.setPlaceholderText("Nova Localização")
        layout.addRow("Localização:", self.localizacao_input)
        
        self.codigo_barras_input = QLineEdit()
        self.codigo_barras_input.setText(self.extintor.codigo_barras)
        self.codigo_barras_input.setPlaceholderText("Digite o novo código de barras (se aplicável).")
        layout.addRow("Codigo de Barras:", self.codigo_barras_input)
                
        self.tipo_cadastro_label = QLabel("Tipo do Extintor:")
        self.tipo_combobox = QComboBox()
        tipos = [
            "",
            "Classe A - Aparas de papel e madeira",
            "Classe B - Líquidos inflamáveis",
            "Classe C - Equipamentos elétricos",
            "Classe D - Metais combustíveis",
            "Classe K - Óleos e gorduras",
        ]
        self.tipo_combobox.addItems(tipos)
        self.tipo_combobox.setCurrentText(self.extintor.tipo)  # Defina o texto selecionado
        layout.addRow(self.tipo_cadastro_label, self.tipo_combobox)

        self.data_fabricacao_input = QDateEdit()
        self.data_fabricacao_input.setDate(self.extintor.data_fabricacao)
        layout.addRow("Nova Data de Fabricação:", self.data_fabricacao_input)

        self.peso_input = QLineEdit()
        self.peso_input.setText(self.extintor.peso)
        self.peso_input.setPlaceholderText("Nova Peso")
        layout.addRow("Peso:", self.peso_input)

        self.pressao_input = QLineEdit()
        self.pressao_input.setText(self.extintor.pressao)
        self.pressao_input.setPlaceholderText("Nova Pressão")
        layout.addRow("Pressão:", self.pressao_input)

        self.data_validade_input = QDateEdit()
        self.data_validade_input.setDate(self.extintor.data_validade)
        layout.addRow("Data de Validade:", self.data_validade_input)

        self.status_label = QLabel("Status do Extintor:")
        self.status_combobox = QComboBox()  # Primeiro, crie o QComboBox
        status = [
            "",
            "Extintor - Ativo",
            "Extintor - Em Manutenção",
            "Extintor - Descartado",
            "Extintor - Vazio",
        ]
        self.status_combobox.addItems(status)
        self.status_combobox.setCurrentText(self.extintor.status)  # Defina o texto selecionado
        layout.addRow(self.status_label, self.status_combobox)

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
        localizacao = self.localizacao_input.text().strip()
        codigo_barras = self.codigo_barras_input.text().strip()
        tipo = self.tipo_combobox.currentText()
        data_fabricacao = self.data_fabricacao_input.date().toPyDate()
        peso = self.peso_input.text().strip()
        pressao = self.pressao_input.text().strip()
        data_validade = self.data_validade_input.date().toPyDate()
        status = self.status_combobox.currentText()

        if localizacao and tipo and status:

            if codigo_barras != self.extintor.codigo_barras:
                self.extintor.codigo_barras = codigo_barras
                
            if localizacao != self.extintor.localizacao:
                self.extintor.localizacao = localizacao
                
            if tipo != self.extintor.tipo:
                self.extintor.tipo = tipo

            if data_fabricacao != self.extintor.data_fabricacao:
                self.extintor.data_fabricacao = data_fabricacao

            if peso != self.extintor.peso:
                self.extintor.peso = peso

            if pressao != self.extintor.pressao:
                self.extintor.pressao = pressao

            if data_validade != self.extintor.data_validade:
                self.extintor.data_validade = data_validade

            if status != self.extintor.status:
                self.extintor.status = status

            self.session.commit()

            QMessageBox.information(self, "Sucesso", "Extintor editado com sucesso.")
            self.accept()
        else:
            QMessageBox.warning(self, "Aviso", "Nenhum campo pode estar em branco.")

class StatusChangeDialog(QDialog):
    def __init__(self, extintor, session, parent=None):
        super().__init__(parent)
        self.extintor = extintor
        self.session = session
        self.setWindowTitle("Street On Fire - Alteração de Status")
        layout = QVBoxLayout()

        status_label = QLabel("Novo Status do Extintor:")
        layout.addWidget(status_label)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Selecione um novo Status", "Extintor - Ativo", "Extintor - Em Manutenção", "Extintor - Descartado", "Extintor - Vazio"])
        layout.addWidget(self.status_combo)

        confirm_button = QPushButton("Confirmar")
        confirm_button.clicked.connect(self.change_status)
        layout.addWidget(confirm_button)

        self.setLayout(layout)

    def change_status(self):
        new_status = self.status_combo.currentText()
        if new_status:
            self.extintor.status = new_status
            self.session.commit()
            QMessageBox.information(self, "Sucesso", "O status do extintor foi atualizado com sucesso.")
            self.accept()