from PyQt5.QtWidgets import (
    QLabel, QLineEdit, QFileDialog, QSizePolicy, QPushButton, QHeaderView, QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QFormLayout, QMessageBox, QHBoxLayout, QComboBox
)
from PyQt5.QtGui import QFont, QFontMetricsF
from Classes.Classes_Modelos import Extintor
from Classes.Classes_Selecao import SelecaoLocais
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

class RelatoriosExtintorForm(QDialog):
    def __init__(self, parent, session):
        super().__init__(parent)

        self.parent = parent
        self.session = session

        self.setWindowTitle("Street On Fire - Relatórios de Extintor")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet("background-color: #f66370;")
        layout = QVBoxLayout()

        # Formulário de entrada de extintores
        form_layout = QFormLayout()

        self.tipo_cadastro_label = QLabel("Filtrar por Tipo do Extintor:")
        self.tipo_combobox = QComboBox()
        tipos = [
            "Todos",
            "Classe A - Aparas de papel e madeira",
            "Classe B - Líquidos inflamáveis",
            "Classe C - Equipamentos elétricos",
            "Classe D - Metais combustíveis",
            "Classe K - Óleos e gorduras",
            "Classe ABC - Múltiplos tipos de fogo",
            "Classe AB - Sólidos e líquidos inflamáveis",
        ]
        self.tipo_combobox.addItems(tipos)

        self.filtro_localizacao_input = QLineEdit()
        self.filtro_localizacao_input.setPlaceholderText("Filtrar por Localização")
        self.filtro_localizacao_input.setReadOnly(True)

        self.status_label = QLabel("Filtrar por Status do Extintor:")
        self.status_combobox = QComboBox()
        status = [
            "Todos",
            "Extintor - Ativo",
            "Extintor - Em Manutenção",
            "Extintor - Descartado",
            "Extintor - Vazio",
        ]
        self.status_combobox.addItems(status)

        self.filtro_localizacao_input.mousePressEvent = self.mostra_opcoes_locais

        form_layout.addRow("Filtrar por Tipo:", self.tipo_combobox)
        form_layout.addRow("Filtrar por Localização:", self.filtro_localizacao_input)
        form_layout.addRow("Filtrar por Status:", self.status_combobox)

        layout.addLayout(form_layout)

        # Tabela para exibir os extintores
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Localização", "Classe do Extintor", "Status"])
        self.table.setStyleSheet("font-size: 14px;")
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.itemClicked.connect(self.remover_extintor_selecionado)

        table_size_policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.table.setSizePolicy(table_size_policy)

        button_layout = QHBoxLayout()
        self.carregar_button = QPushButton("Carregar")
        self.carregar_button.setStyleSheet("background-color: #008CBA; color: white; padding: 10px 20px; border: none; font-size: 16px;")
        self.carregar_button.clicked.connect(self.carregar_extintores)

        self.btn_limpar_filtros = QPushButton("Limpar Filtros")
        self.btn_limpar_filtros.setStyleSheet("background-color: #f44336; color: white; padding: 10px 20px; border: none; font-size: 16px;")
        self.btn_limpar_filtros.clicked.connect(self.limpar_tabela)

        self.gerar_relatorio_button = QPushButton("Gerar Relatório")
        self.gerar_relatorio_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px 20px; border: none; font-size: 16px;")
        self.gerar_relatorio_button.clicked.connect(self.gerar_relatorio)

        button_layout.addWidget(self.carregar_button)
        button_layout.addWidget(self.gerar_relatorio_button)
        button_layout.addWidget(self.btn_limpar_filtros)

        layout.addWidget(self.table)
        layout.addLayout(button_layout)

        self.extintores = []

        self.setLayout(layout)

    def carregar_extintores(self):
        tipo_filtro = self.tipo_combobox.currentText()
        localizacao_filtro = self.filtro_localizacao_input.text()
        status_filtro = self.status_combobox.currentText()

        extintores = self.session.query(Extintor).all()
        extintores_filtrados = []

        for extintor in extintores:
            if (tipo_filtro == "Todos" or tipo_filtro in extintor.tipo) and \
               (not localizacao_filtro or localizacao_filtro.lower() in extintor.localizacao.lower()) and \
               (status_filtro == "Todos" or status_filtro in extintor.status):
                extintores_filtrados.append(extintor)

        for extintor in extintores_filtrados:
            self.adicionar_extintor_tabela(extintor)

    def mostra_opcoes_locais(self, event):
        selected_local = SelecaoLocais(self.session)
        result = selected_local.exec_()

        if result == QDialog.Accepted:
            selected_local = selected_local.selected_local
            if selected_local:
                self.filtro_localizacao_input.setText(selected_local)

    def adicionar_extintor_tabela(self, extintor):
        rowPosition = self.table.rowCount()
        self.table.insertRow(rowPosition)
        self.table.setItem(rowPosition, 0, QTableWidgetItem(extintor.localizacao))
        self.table.setItem(rowPosition, 1, QTableWidgetItem(extintor.tipo))
        self.table.setItem(rowPosition, 2, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)

    def aplicar_filtro(self):
        self.carregar_extintores()

    def remover_extintor_selecionado(self, item):
        row = item.row()

        if row >= 0 and row < len(self.extintores):
            extintor = self.extintores[row]
            opcao = QMessageBox.question(
                self, "Remover Extintor",
                f"Tem certeza de que deseja remover o Extintor de '{extintor.localizacao}' da lista?",
                QMessageBox.Yes | QMessageBox.No
            )

            if opcao == QMessageBox.Yes:
                self.extintores.pop(row)
                self.aplicar_filtro()

    def adicionar_extintor_tabela(self, extintor):
        rowPosition = self.table.rowCount()
        self.table.insertRow(rowPosition)
        self.table.setItem(rowPosition, 0, QTableWidgetItem(extintor.localizacao))
        self.table.setItem(rowPosition, 1, QTableWidgetItem(extintor.tipo))
        self.table.setItem(rowPosition, 2, QTableWidgetItem(extintor.status))

        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)

    def limpar_tabela(self):
        self.table.setRowCount(0)
        self.tipo_combobox.setCurrentIndex(0)
        self.filtro_localizacao_input.clear()
        self.status_combobox.setCurrentIndex(0)

    def gerar_relatorio(self):
        # Verifique se há dados na tabela
        if self.table.rowCount() == 0:
            QMessageBox.warning(self, "Aviso", "Não há dados na tabela para exportar para PDF.")
            return

        # Solicitar o nome do arquivo de destino
        filename, _ = QFileDialog.getSaveFileName(self, "Salvar PDF", "", "PDF Files (*.pdf)")
        if filename:
            try:
                buffer = BytesIO()

                # Configurar o PDF
                pdf = SimpleDocTemplate(buffer, pagesize=landscape(letter))
                elements = []

                # Adicione o título centralizado
                title = "RELATORIO DE EXTINTORES"
                style = getSampleStyleSheet()["Title"]
                title_paragraph = Paragraph(title, style)
                title_paragraph.alignment = 1  # 1 = centralizado
                elements.append(title_paragraph)

                # Configurar a fonte e o tamanho do texto
                font_name = "Helvetica"  # Use o nome da fonte padrão do Qt
                font_size = 4  # Tamanho da fonte inicial

                # Obter os dados da tabela
                table_data = []
                header_labels = []

                for column in range(self.table.columnCount()):
                    header_item = self.table.horizontalHeaderItem(column)
                    header_labels.append(header_item.text())

                for row in range(self.table.rowCount()):
                    row_data = []
                    for column in range(self.table.columnCount()):
                        item = self.table.item(row, column)
                        row_data.append(item.text())
                    table_data.append(row_data)

                # Adicionar uma coluna extra com campos em branco
                for row_data in table_data:
                    row_data.append("(    )")

                # Calcular larguras das colunas
                column_widths = [0] * len(table_data[0])

                for row_data in table_data:
                    for column, cell_text in enumerate(row_data):
                        cell_width = QFontMetricsF(QFont(font_name, font_size)).width(cell_text)
                        if cell_width > column_widths[column]:
                            column_widths[column] = cell_width

                # Redimensionar colunas para caber no conteúdo
                for col, width in enumerate(column_widths):
                    self.table.setColumnWidth(col, int(width) + 20)  # Converta a largura para um número inteiro

                # Construir a tabela com os estilos
                data = [header_labels] + table_data
                table = Table(data)
                style = TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),  # Cor de fundo do cabeçalho
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),  # Cor do texto do cabeçalho
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),  # Alinhamento central
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),  # Fonte em negrito para o cabeçalho
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),  # Espaçamento inferior do cabeçalho
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),  # Cor de fundo das células de dados
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)  # Linhas divisórias
                ])

                table.setStyle(style)
                elements.append(table)

                # Construir o PDF
                elements.append(Spacer(1, inch))
                pdf.build(elements)

                # Exportar o PDF para o arquivo
                with open(filename, 'wb') as f:
                    f.write(buffer.getvalue())

                self.session.commit()

                QMessageBox.information(self, "Sucesso", "PDF exportado com sucesso.")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao exportar PDF: {str(e)}")