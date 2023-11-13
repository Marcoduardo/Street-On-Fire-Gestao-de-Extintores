import requests, os, tempfile
from datetime import datetime
from sqlalchemy import or_
from Classes.Classes_Modelos import Extintor, Registro, ChecklistItem
from Classes.Classes_Selecao import SelecaoExtintores, SelecaoResponsavel, DetalhesChecklistSelecao
from PyQt5.QtCore import Qt, QDateTime, QDate
from PyQt5.QtGui import QColor, QPalette, QIcon
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import (
    QLabel, QPushButton, QTableWidgetItem, QHeaderView,  QLineEdit, QDateEdit,
    QVBoxLayout, QDialog, QMessageBox, QTextEdit, QTableWidget, QSizePolicy,
    QHBoxLayout, QSpacerItem, QTabWidget, QWidget, QFormLayout, QGroupBox,
    QCheckBox, QAbstractItemView
)

class RegistroChecklist(QDialog):
    def __init__(self, parent, session):
        super().__init__(parent)

        self.parent = parent
        self.session = session
        self.extintor_id = None

        self.setWindowTitle("Street On Fire - Checklist de Extintores")
        self.setGeometry(100, 100, 600, 700)
        self.setStyleSheet("background-color: #f66370;")
        # Defina uma paleta de cores personalizada para o formulário
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#f0f0f0"))
        palette.setColor(QPalette.WindowText, QColor("#000000"))
        palette.setColor(QPalette.Button, QColor("#007BFF"))
        palette.setColor(QPalette.ButtonText, QColor("#ffffff"))
        self.setPalette(palette)

        self.extintor_codigo_input = QLineEdit()
        self.extintor_codigo_input.setReadOnly(True)
        self.extintor_codigo_input.setPlaceholderText("Clique aqui e selecione o extintor.")

        self.tipo_input = QLineEdit()
        self.tipo_input.setReadOnly(True)
        self.tipo_input.setPlaceholderText("Tipo do extintor escolhido.")

        self.localizacao_input = QLineEdit()
        self.localizacao_input.setReadOnly(True)
        self.localizacao_input.setPlaceholderText("Localização do extintor escolhido.")

        self.status_input = QLineEdit()
        self.status_input.setReadOnly(True)
        self.status_input.setPlaceholderText("Status do extintor escolhido.")

        self.responsavel_input = QLineEdit()
        self.responsavel_input.setReadOnly(True)
        self.responsavel_input.setPlaceholderText("Selecione o Tec. Segurança ou Responsável.")

        self.data_manutencao_input = QDateEdit()
        self.validade_manutencao_input = QDateEdit()
        self.data_manutencao_input.setDate(QDate.currentDate())
        self.validade_manutencao_input.setDate(QDate.currentDate())

        self.observacoes_input = QTextEdit()
        self.observacoes_input.setPlaceholderText("Preencha as observações do checklist.")

        today = QDate.currentDate()
        one_month_later = today.addMonths(1)
        self.validade_manutencao_input.setDate(one_month_later)

        self.checklist_group = QGroupBox("Checklist")
        self.checklist_layout = QFormLayout()
        self.checklist_inputs = {}
        checklist_items = [
            "Verificado o Lacre", "Verificado o Manômetro", "Verificado o Suporte", 
            "Verificado a Identificação", "Verificado o Bico/Difusor", "Verificado o Suporte", 
            "Verificado a Localização", "Verificado a Validade", "Verificado a Alavanca/Pistola",
            "Verificado o Reteste", "Extintor Desobstruído", "Verificado a Fixação"
        ]

        row_layout = QHBoxLayout()
        current_row = 0

        for item in checklist_items:
            checkbox = QCheckBox(item)
            self.checklist_inputs[item] = checkbox
            row_layout.addWidget(checkbox)

            checkbox.stateChanged.connect(self.checkbox_color_changed)

            current_row += 1

            if current_row >= 2:
                self.checklist_layout.addRow(row_layout)
                row_layout = QHBoxLayout()
                current_row = 0

        if current_row > 0:
            self.checklist_layout.addRow(row_layout)

        self.checklist_group.setLayout(self.checklist_layout)

        self.registrar_button = QPushButton("Registrar Checklist")
        self.registrar_button.setStyleSheet("background-color: #007BFF; color: white;")

        self.registrar_button.clicked.connect(self.registrar_checklist)
        self.extintor_codigo_input.mousePressEvent = self.mostra_opcoes_extintores
        self.responsavel_input.mousePressEvent = self.mostra_opcoes_responsavel

        form_layout = QFormLayout()
        form_layout.addRow("Extintor:", self.extintor_codigo_input)
        form_layout.addRow("Tipo de Extintor:", self.tipo_input)
        form_layout.addRow("Localização:", self.localizacao_input)
        form_layout.addRow("Status do Extintor:", self.status_input)
        form_layout.addRow("Tec. Segurança ou Responsável:", self.responsavel_input)
        form_layout.addRow("Data de Manutenção:", self.data_manutencao_input)
        form_layout.addRow("Validade da Manutenção:", self.validade_manutencao_input)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.registrar_button)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addWidget(self.checklist_group)
        main_layout.addWidget(QLabel("Observações:"))
        main_layout.addWidget(self.observacoes_input)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def checkbox_color_changed(self, state):
        sender = self.sender()
        if state == Qt.Checked:
            sender.setStyleSheet("color: green;")
        else:
            sender.setStyleSheet("color: red;")
        sender.update()

    def verificar_registro_existente(self, extintor_id, data_manutencao):
        registro_existente = self.session.query(Registro).filter(
            Registro.extintor_id == extintor_id,
            Registro.data_manutencao == data_manutencao
        ).first()

        return registro_existente

    def registrar_checklist(self):
        extintor_codigo = self.extintor_codigo_input.text()
        tipo_extintor = self.tipo_input.text()
        localizacao_extintor = self.localizacao_input.text()
        status_extintor = self.status_input.text()
        responsavel = self.responsavel_input.text()
        data_manutencao = self.data_manutencao_input.date().toPyDate()
        validade_manutencao = self.validade_manutencao_input.date().toPyDate()
        observacoes = self.observacoes_input.toPlainText()
        current_date = QDate.currentDate()

        # Verifica as regras de validação
        if not extintor_codigo or not data_manutencao or not responsavel or not validade_manutencao or not observacoes:
            QMessageBox.critical(self.parent, "Erro", "Por favor, preencha todos os campos obrigatórios.")
            return

        elif status_extintor not in ["Extintor - Ativo", "Extintor - Em Manutenção"]:
            QMessageBox.critical(self.parent, "Erro", "O status do extintor deve estar 'Ativo' ou em 'Manutenção.'")
            return

        elif data_manutencao > current_date:
            QMessageBox.critical(self.parent, "Erro", "A data da manutenção não pode ser superior à data atual.")
            return

        elif validade_manutencao < current_date:
            QMessageBox.critical(self.parent, "Erro", "A data de validade da manutenção não pode ser inferior à data atual.")
            return

        elif validade_manutencao == data_manutencao:
            QMessageBox.critical(self.parent, "Erro", "A data de validade da manutenção não pode ser igual à data de manutenção.")
            return

        # Verifique se já existem registros de checklist para o mesmo extintor e data de manutenção
        registros_existente = self.session.query(Registro).filter(
            Registro.extintor_id == extintor_codigo,
        ).all()

        if registros_existente:
            # Registros já existem, pergunte ao usuário se deseja continuar, sobrescrever ou cancelar
            dialog = RegistrosExistenteDialog(self.session, registros_existente)
            result = dialog.exec_()

            if result == QDialog.Accepted:
                opcao = dialog.opcao_selecionada
                if opcao == "cancelar":
                    # Cancelar o cadastro, simplesmente feche a janela de diálogo sem salvar
                    dialog.close()
                    return
                elif opcao == "sobrescrever":
                    # Exclua todos os registros com o mesmo ID de extintor e a mesma data de manutenção
                    for registro in registros_existente:
                        self.session.delete(registro)
                    self.session.commit()

        try:
            # Crie um registro
            registro = Registro(
                data_registro=QDateTime.currentDateTime().toPyDateTime(),
                extintor_id=extintor_codigo,
                tipo=tipo_extintor,
                localizacao=localizacao_extintor,
                status_extintor=status_extintor,
                responsavel=responsavel,
                data_manutencao=data_manutencao,
                validade_manutencao=validade_manutencao,
                observacoes=observacoes,
                baixa=False  # Certifique-se de que o novo registro não esteja baixo
            )

            # Verifique se o extintor existe
            extintor = self.session.query(Extintor).filter(Extintor.id == extintor_codigo).first()

            if extintor:
                # Atualize as datas no extintor original
                extintor.data_ultima_manutencao = data_manutencao
                extintor.data_proxima_manutencao = validade_manutencao

                # Agora, busque todos os extintores com o mesmo id e atualize suas datas também
                extintores_similares = self.session.query(Extintor).filter(Extintor.id == extintor.id).all()
                
                for extintor_similar in extintores_similares:
                    extintor_similar.data_ultima_manutencao = data_manutencao
                    extintor_similar.data_proxima_manutencao = validade_manutencao
                
                self.session.commit()
            else:
                QMessageBox.warning(self.parent, "Aviso", "Extintor não encontrado.")

            # Marque todos os registros anteriores do mesmo extintor como baixos
            registros_antigos = self.session.query(Registro).filter(
                Registro.extintor_id == extintor_codigo,
                Registro.id != registro.id  # Excluir o novo registro da atualização
            ).all()

            for registro_antigo in registros_antigos:
                registro_antigo.baixa = True

            # Crie e associe os itens do checklist
            for item, checkbox in self.checklist_inputs.items():
                checklist_item = ChecklistItem(description=item, checked=checkbox.isChecked())
                registro.checklist_items.append(checklist_item)

            self.session.add(registro)
            self.session.commit()

            QMessageBox.information(self.parent, "Sucesso", "Checklist registrado com sucesso!")

            # Limpa os campos e reseta a data, após o registro bem sucedido.
            self.extintor_codigo_input.clear()
            self.observacoes_input.clear()
            self.tipo_input.clear()
            self.localizacao_input.clear()
            self.status_input.clear()
            self.responsavel_input.clear()
            self.data_manutencao_input.setDate(QDate.currentDate())
            today = QDate.currentDate()
            one_month_later = today.addMonths(1)
            self.validade_manutencao_input.setDate(one_month_later)

            self.accept()

        except Exception as e:
            QMessageBox.critical(self.parent, "Erro", f"Ocorreu um erro: {e}")

    def mostra_opcoes_responsavel(self, event):
        selecao_responsavel = SelecaoResponsavel(self.session)
        result = selecao_responsavel.exec_()

        if result == QDialog.Accepted:
            selected_responsavel = selecao_responsavel.selected_responsavel
            if selected_responsavel:
                self.responsavel_input.setText(selected_responsavel)

    def mostra_opcoes_extintores(self, event):
        selecao_extintores = SelecaoExtintores(self.session)
        result = selecao_extintores.exec_()

        if result == QDialog.Accepted:
            selected_extintor = selecao_extintores.selected_extintor
            if selected_extintor:
                self.atualizar_campos_extintor(selected_extintor)

    def atualizar_campos_extintor(self, extintor_codigo):
        # Recupere o extintor com base no código
        extintor = self.session.query(Extintor).filter(Extintor.id == int(extintor_codigo)).first()

        # Atualize os campos com os dados do extintor
        if extintor:
            self.extintor_codigo_input.setText(str(extintor.id))
            self.tipo_input.setText(extintor.tipo)
            self.localizacao_input.setText(extintor.localizacao)
            self.status_input.setText(extintor.status)
        else:
            QMessageBox.warning(self.parent, "Aviso", "Extintor não encontrado.")

class RegistrosExistenteDialog(QDialog):
    def __init__(self, session, registros_existente):
        super().__init__()
        self.setWindowTitle("Street On Fire - Checklist Existentes:")
        
        self.details_dialog = None
        self.opcao_selecionada = None
        self.setStyleSheet("background-color: #f66370;")        
        self.session = session
        layout = QVBoxLayout()

        label = QLabel("Registros de Checklist Existentes (Últimos 15 registros):")
        label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(label)

        # Limita a exibição a 15 registros no máximo
        registros_a_mostrar = registros_existente[:15]

        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(5)
        self.table_widget.setHorizontalHeaderLabels(["ID Checklist", "Tipo", "Localização", "Manutenção", "Validade"])
        self.table_widget.setStyleSheet("border: 1px solid #ccc; font-size: 14px;")

        for i, registro in enumerate(registros_a_mostrar):
            self.table_widget.insertRow(i)
            self.table_widget.setItem(i, 0, QTableWidgetItem(str(registro.id)))
            self.table_widget.setItem(i, 1, QTableWidgetItem(registro.tipo))
            self.table_widget.setItem(i, 2, QTableWidgetItem(registro.localizacao))
            self.table_widget.setItem(i, 3, QTableWidgetItem(registro.data_manutencao.strftime("%d-%m-%Y")))
            self.table_widget.setItem(i, 4, QTableWidgetItem(registro.validade_manutencao.strftime("%d-%m-%Y")))

        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table_widget.setSelectionMode(QAbstractItemView.SingleSelection)

        self.table_widget.itemClicked.connect(self.mostra_detalhes_checklist)

        layout.addWidget(self.table_widget)

        # Adicione um botão "Sobrescrever" e "Cancelar" e "Ignorar"
        button_layout = QHBoxLayout()
        sobrescrever_button = QPushButton("Sobrescrever Todos")
        cancelar_button = QPushButton("Cancelar")
        ignorar_button = QPushButton("Ignorar")

        sobrescrever_button.setStyleSheet("font-size: 14px;")
        cancelar_button.setStyleSheet("font-size: 14px;")
        ignorar_button.setStyleSheet("font-size: 14px;")

        button_layout.addWidget(sobrescrever_button)
        button_layout.addWidget(cancelar_button)
        button_layout.addWidget(ignorar_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Conecte os sinais de clique dos botões aos métodos correspondentes
        sobrescrever_button.clicked.connect(self.on_sobrescrever_clicked)
        cancelar_button.clicked.connect(self.on_cancelar_clicked)
        ignorar_button.clicked.connect(self.on_ignorar_clicked)

        # Defina os botões como atributos da classe para acessá-los posteriormente
        self.sobrescrever_button = sobrescrever_button
        self.cancelar_button = cancelar_button
        self.ignorar_button = ignorar_button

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
        
    def on_sobrescrever_clicked(self):
        confirmacao = QMessageBox.question(
            self, "Confirmação", "Tem certeza de que deseja sobrescrever todos os checklists anteriores?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmacao == QMessageBox.Yes:
            self.opcao_selecionada = "sobrescrever"
            self.accept()

    def on_cancelar_clicked(self):
        # Lógica para lidar com o clique no botão "Cancelar"
        self.opcao_selecionada = "cancelar"
        self.accept()  # Fecha a janela de diálogo com QDialog.Rejected

    def on_ignorar_clicked(self):
        # Lógica para lidar com o clique no botão "Ignorar"
        self.opcao_selecionada = "ignorar"
        self.accept()  # Fecha a janela de diálogo com QDialog.Accepted

    def closeEvent(self, event):
        self.opcao_selecionada = "cancelar"
        self.accept()  # Fecha a janela

    def mostra_detalhes_checklist(self, item):
        row = item.row()
        id = self.table_widget.item(row, 0).text()
        registro = self.session.query(Registro).filter_by(id=id).first()

        if registro:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesChecklistSelecao(registro, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Detalhes do Checklist")
            self.details_dialog.exec_()

class ChecklistRegistrados(QtWidgets.QWidget):
    def __init__(self, parent, session):
        super().__init__()
        self.parent = parent
        self.session = session
        self.details_dialog = None
        self.setWindowTitle("Street On Fire - Checklists Cadastrados")

        layout = QVBoxLayout()

        # Adicione os elementos de pesquisa à interface de usuário na guia de saídas
        search_layout = QHBoxLayout()
        self.search_line_edit = QLineEdit()
        self.search_line_edit.setPlaceholderText("Pesquisar por Id, Tipo e Localização, Status e Responsavel")

        self.search_button = QPushButton("Pesquisar / Carregar")
        self.search_button.clicked.connect(self.pesquisa_checklist_por_campos)

        # Conecte o sinal textChanged ao método de pesquisa
        self.search_line_edit.textChanged.connect(self.pesquisa_checklist_por_campos)

        search_layout.addWidget(self.search_line_edit)
        search_layout.addWidget(self.search_button)
        layout.addLayout(search_layout)
        
        # Adicione um espaço em branco entre o botão de pesquisa e a tabela
        spacer_middle = QSpacerItem(40, 10, QSizePolicy.Minimum, QSizePolicy.Fixed)
        layout.addItem(spacer_middle)

        self.checklist_table = QTableWidget()
        self.checklist_table.setColumnCount(9)
        self.checklist_table.setHorizontalHeaderLabels(["ID Extintor", "Tipo", "Localização", "Status", "Responsavel", "Data Registro", "Data Manutenção", "Validade", "Observações"])

        self.checklist_table.itemClicked.connect(self.mostra_detalhes_checklist)

        table_size_policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.checklist_table.setSizePolicy(table_size_policy)

        self.checklist_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.checklist_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.checklist_table.setSelectionMode(QTableWidget.SingleSelection)
        self.checklist_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Estilize a tabela de saídas usando CSS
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
        self.checklist_table.setStyleSheet(table_style)

        layout.addWidget(self.checklist_table)

        self.atualiza_tabela_checklist()
        self.aplicar_estilo_tabela(self.checklist_table)
        self.setLayout(layout)

    def pesquisa_checklist_por_campos(self):
        termo_pesquisa = self.search_line_edit.text()
        registros = self.session.query(Registro).filter(
            or_(
                Registro.extintor_id.ilike(f'%{termo_pesquisa}%'),
                Registro.tipo.ilike(f'%{termo_pesquisa}%'),
                Registro.localizacao.ilike(f'%{termo_pesquisa}%'),
                Registro.status_extintor.ilike(f'%{termo_pesquisa}%'),
                Registro.responsavel.ilike(f'%{termo_pesquisa}%'),
                Registro.data_registro.ilike(f'%{termo_pesquisa}%'),
                Registro.data_manutencao.ilike(f'%{termo_pesquisa}%'),
                Registro.validade_manutencao.ilike(f'%{termo_pesquisa}%'),
                Registro.observacoes.ilike(f'%{termo_pesquisa}%')
            )
        ).all()

        self.checklist_table.setRowCount(len(registros))

        for row, registro in enumerate(registros):
            data_registro = registro.data_registro.strftime('%d/%m/%Y') if registro.data_registro else 'N/A'
            data_manutencao = registro.data_manutencao.strftime('%d/%m/%Y') if registro.data_manutencao else 'N/A'
            validade_manutencao = registro.validade_manutencao.strftime('%d/%m/%Y') if registro.validade_manutencao else 'N/A'
            observacoes = registro.observacoes if registro.observacoes else ""

            self.checklist_table.setItem(row, 0, QTableWidgetItem(registro.extintor_id if registro.extintor_id else 'N/A'))
            self.checklist_table.setItem(row, 1, QTableWidgetItem(registro.tipo if registro.tipo else 'N/A'))
            self.checklist_table.setItem(row, 2, QTableWidgetItem(registro.localizacao if registro.localizacao else 'N/A'))
            self.checklist_table.setItem(row, 3, QTableWidgetItem(registro.status_extintor if registro.status_extintor else 'N/A'))
            self.checklist_table.setItem(row, 4, QTableWidgetItem(registro.responsavel if registro.responsavel else 'N/A'))
            self.checklist_table.setItem(row, 5, QTableWidgetItem(data_registro))
            self.checklist_table.setItem(row, 6, QTableWidgetItem(data_manutencao))
            self.checklist_table.setItem(row, 7, QTableWidgetItem(validade_manutencao))
            self.checklist_table.setItem(row, 8, QTableWidgetItem(observacoes))

        self.aplicar_estilo_tabela(self.checklist_table)

    def atualiza_tabela_checklist(self):
        registros = self.session.query(Registro).all()
        self.checklist_table.setRowCount(len(registros))

        for row, registro in enumerate(registros):
            data_registro = registro.data_registro.strftime('%d/%m/%Y') if registro.data_registro else 'N/A'
            data_manutencao = registro.data_manutencao.strftime('%d/%m/%Y') if registro.data_manutencao else 'N/A'
            validade_manutencao = registro.validade_manutencao.strftime('%d/%m/%Y') if registro.validade_manutencao else 'N/A'
            observacoes = registro.observacoes if registro.observacoes else ""

            self.checklist_table.setItem(row, 0, QTableWidgetItem(registro.extintor_id if registro.extintor_id else 'N/A'))
            self.checklist_table.setItem(row, 1, QTableWidgetItem(registro.tipo if registro.tipo else 'N/A'))
            self.checklist_table.setItem(row, 2, QTableWidgetItem(registro.localizacao if registro.localizacao else 'N/A'))
            self.checklist_table.setItem(row, 3, QTableWidgetItem(registro.status_extintor if registro.status_extintor else 'N/A'))
            self.checklist_table.setItem(row, 4, QTableWidgetItem(registro.responsavel if registro.responsavel else 'N/A'))
            self.checklist_table.setItem(row, 5, QTableWidgetItem(data_registro))
            self.checklist_table.setItem(row, 6, QTableWidgetItem(data_manutencao))
            self.checklist_table.setItem(row, 7, QTableWidgetItem(validade_manutencao))
            self.checklist_table.setItem(row, 8, QTableWidgetItem(observacoes))
        
        self.aplicar_estilo_tabela(self.checklist_table)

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

    def mostra_detalhes_checklist(self, item):
        row = item.row()
        registro_id = self.checklist_table.item(row, 0).text()
        registro = self.session.query(Registro).filter_by(extintor_id=registro_id).first()

        if registro:
            if self.details_dialog and self.details_dialog.isVisible():
                self.details_dialog.accept()

            self.details_dialog = DetalhesChecklist(registro, self.session, self, parent=self)
            self.details_dialog.setWindowTitle("Street On Fire - Detalhes do Checklist")
            self.details_dialog.exec_()

class DetalhesChecklist(QDialog):
    def __init__(self, registro, session, main_window, parent=None):
        super().__init__(parent)
        self.registro = registro
        self.session = session
        self.main_window = main_window
        
        layout = QVBoxLayout()
        self.setStyleSheet("background-color: #f66370;")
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

        # Primeiro crie o layout de botões
        button_layout = QHBoxLayout()

        manutencao_button = QPushButton("Atualizar Manutenção")
        manutencao_button.clicked.connect(self.edita_datas)
        button_layout.addWidget(manutencao_button)

        # Adicione os botões ao layout de botões
        edit_button = QPushButton("Editar Checklist")
        edit_button.clicked.connect(self.edita_registro)
        button_layout.addWidget(edit_button)

        del_button = QPushButton("Apagar Checklist")
        del_button.clicked.connect(self.apaga_registro)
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

    def edita_datas(self):
        edit_datas_dialog = EditarDatasDialog(self.registro, self.session, parent=self)
        edit_datas_dialog.setWindowTitle("Street On Fire - Edição de Datas")

        result = edit_datas_dialog.exec_()

        if result == QDialog.Accepted:
            self.accept()

    def edita_registro(self):
        registro = self.session.query(Registro).filter_by(id=self.registro.id).first()

        if registro:
            edit_dialog = EditarRegistro(self.session, registro, self.main_window, parent=self)
            edit_dialog.setWindowTitle("Street On Fire - Edição de Checklist")

            result = edit_dialog.exec_()

            if result == QDialog.Accepted:
                self.accept()

    def apaga_registro(self):
        confirmacao = QMessageBox.question(
            self, "Confirmação", "Tem certeza de que deseja apagar o Checklist?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmacao == QMessageBox.Yes:
            registro = self.session.query(Registro).filter_by(id=self.registro.id).first()

            if registro:
                self.session.delete(registro)

                self.session.commit()

                QMessageBox.information(self, "Sucesso", "Checklist excluído com sucesso.")
                self.accept() 

class EditarRegistro(QDialog):

    def __init__(self, session, registro, main_window, parent=None):
        super().__init__(parent)
        self.session = session
        self.registro = registro
        self.main_window = main_window
        self.setGeometry(100, 100, 600, 400)

        layout = QFormLayout()

        self.extintor_id_input = QLineEdit()
        self.extintor_id_input.setText(self.registro.extintor_id)
        self.extintor_id_input.setPlaceholderText("Selecione o Novo Extintor")
        layout.addRow("Extintor:", self.extintor_id_input)
        self.extintor_id_input.setReadOnly(True)

        self.tipo_input = QLineEdit()
        self.tipo_input.setText(self.registro.tipo)
        self.tipo_input.setPlaceholderText("Tipo")
        layout.addRow("Tipo:", self.tipo_input)
        self.tipo_input.setReadOnly(True)

        self.localizacao_input = QLineEdit()
        self.localizacao_input.setText(self.registro.localizacao)
        self.localizacao_input.setPlaceholderText("Localização")
        layout.addRow("Localização:", self.localizacao_input)
        self.localizacao_input.setReadOnly(True)

        self.status_extintor_input = QLineEdit()
        self.status_extintor_input.setText(self.registro.status_extintor)
        self.status_extintor_input.setPlaceholderText("Status do Extintor")
        layout.addRow("Status do Extintor:", self.status_extintor_input)
        self.status_extintor_input.setReadOnly(True)

        self.responsavel_input = QLineEdit()
        self.responsavel_input.setText(self.registro.responsavel)
        self.responsavel_input.setPlaceholderText("Responsável")
        layout.addRow("Responsável:", self.responsavel_input)

        self.data_manutencao_input = QDateEdit()
        layout.addRow("Data de Manutenção:", self.data_manutencao_input)
        self.data_manutencao_input.setDate(self.registro.data_manutencao)

        self.validade_manutencao_input = QDateEdit()
        layout.addRow("Validade da Manutenção:", self.validade_manutencao_input)
        self.validade_manutencao_input.setDate(self.registro.validade_manutencao)

        self.observacoes_input = QTextEdit()
        self.observacoes_input.setText(self.registro.observacoes)
        self.observacoes_input.setPlaceholderText("Observações")
        layout.addRow("Observações:", self.observacoes_input)

        self.responsavel_input.mousePressEvent = self.mostra_opcoes_responsavel
        self.extintor_id_input.mousePressEvent = self.mostra_opcoes_extintores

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
        extintor_id = self.extintor_id_input.text().strip()
        tipo = self.tipo_input.text().strip()
        localizacao = self.localizacao_input.text().strip()
        status_extintor = self.status_extintor_input.text().strip()
        responsavel = self.responsavel_input.text().strip()
        data_manutencao = self.data_manutencao_input.date().toPyDate()
        validade_manutencao = self.validade_manutencao_input.date().toPyDate()
        observacoes = self.observacoes_input.toPlainText()

        if extintor_id and tipo and localizacao and status_extintor and responsavel and data_manutencao and validade_manutencao:

            if extintor_id != self.registro.extintor_id:
                self.registro.extintor_id = extintor_id

            if tipo != self.registro.tipo:
                self.registro.tipo = tipo

            if localizacao != self.registro.localizacao:
                self.registro.localizacao = localizacao

            if status_extintor != self.registro.status_extintor:
                self.registro.status_extintor = status_extintor

            if responsavel != self.registro.responsavel:
                self.registro.responsavel = responsavel

            if data_manutencao != self.registro.data_manutencao:
                self.registro.data_manutencao = data_manutencao

            if validade_manutencao != self.registro.validade_manutencao:
                self.registro.validade_manutencao = validade_manutencao

            if observacoes != self.registro.observacoes:
                self.registro.observacoes = observacoes

            self.session.commit()

            QMessageBox.information(self, "Sucesso", "Checklist editado com sucesso.")
            self.accept()
        else:
            QMessageBox.warning(self, "Aviso", "Nenhum campo pode estar em branco.")

    def mostra_opcoes_responsavel(self, event):    
        selecao_responsavel = SelecaoResponsavel(self.session)
        result = selecao_responsavel.exec_()

        if result == QDialog.Accepted:
            selected_responsavel = selecao_responsavel.selected_responsavel
            if selected_responsavel:
                self.responsavel_input.setText(selected_responsavel)

    def mostra_opcoes_extintores(self, event):    
        selecao_extintores = SelecaoExtintores(self.session)
        result = selecao_extintores.exec_()

        if result == QDialog.Accepted:
            selected_extintor = selecao_extintores.selected_extintor
            if selected_extintor:
                self.atualizar_campos_extintor(selected_extintor)

    def atualizar_campos_extintor(self, extintor_codigo):
        # Recupere o extintor com base no código
        extintor = self.session.query(Extintor).filter(Extintor.id == int(extintor_codigo)).first()

        # Atualize os campos com os dados do extintor
        if extintor:
            self.extintor_id_input.setText(str(extintor.id))
            self.tipo_input.setText(extintor.tipo)
            self.localizacao_input.setText(extintor.localizacao)
            self.status_extintor_input.setText(extintor.status)
        else:
            QMessageBox.warning(self.parent, "Aviso", "Extintor não encontrado.")

class EditarDatasDialog(QDialog):
    def __init__(self, registro, session, parent=None):
        super().__init__(parent)
        self.registro = registro
        self.session = session

        layout = QVBoxLayout()

        validade_label = QLabel("Preencha com a nova data de validade:")
        layout.addWidget(validade_label)

        self.validade_manutencao_edit = QDateEdit()
        self.validade_manutencao_edit.setDate(self.registro.validade_manutencao)  # Define a data inicial, se houver
        layout.addWidget(self.validade_manutencao_edit)

        manutencao_label = QLabel("Preencha com a data da proxima manutenção:")
        layout.addWidget(manutencao_label)

        self.manutencao_date_edit = QDateEdit()
        self.manutencao_date_edit.setDate(self.registro.data_manutencao)  # Define a data inicial, se houver
        layout.addWidget(self.manutencao_date_edit)

        confirm_button = QPushButton("Salvar Alterações")
        confirm_button.clicked.connect(self.salvar_alteracoes)
        layout.addWidget(confirm_button)

        self.setLayout(layout)

    def salvar_alteracoes(self):
        nova_validade = self.validade_manutencao_edit.date().toPyDate()
        nova_manutencao = self.manutencao_date_edit.date().toPyDate()
        current_date = datetime.now().date()

        if nova_validade < current_date:
            QMessageBox.critical(self, "Erro", "A data de validade da manutenção não pode ser inferior à data atual.")
        elif nova_manutencao > current_date:
            QMessageBox.critical(self, "Erro", "A data de manutenção não pode ser superior à data atual.")
        elif nova_validade == nova_manutencao:
            QMessageBox.critical(self, "Erro", "A data de validade da manutenção não pode ser igual à data de manutenção.")
        else:
            self.registro.validade_manutencao = nova_validade
            self.registro.data_manutencao = nova_manutencao

            try:
                self.session.commit()  # Salva as alterações no banco de dados
                QMessageBox.information(self, "Sucesso", "Datas atualizadas com sucesso.")
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Erro ao Salvar", str(e))