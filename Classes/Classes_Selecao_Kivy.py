from kivy.uix.modalview import ModalView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.checkbox import CheckBox
from Classes.Classes_Modelos import Extintor

class SelecaoExtintoresKivy(ModalView):
    def __init__(self, session, callback, **kwargs):
        super(SelecaoExtintoresKivy, self).__init__(**kwargs)

        self.session = session
        self.callback = callback
        self.selected_extintor = None
        self.extintores = []

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Adiciona widgets ao layout
        self.add_widgets_to_layout(layout)

        # Adiciona o layout ao conteúdo do ModalView
        self.add_widget(layout)

        self.load_extintores()

    def add_widgets_to_layout(self, layout):
        # Adiciona um botão de voltar
        back_button = Button(
            text='Voltar',
            size_hint_y=None,
            height=50,
            on_press=self.go_back
        )
        layout.add_widget(back_button)

        # Campo de pesquisa por código de barras
        self.search_codigo_barras_input = self.create_text_input(
            hint_text="Pesquisar por Código de Barra"
        )
        self.search_codigo_barras_input.bind(text=self.search_extintores_codigo_barras)

        # Campo de pesquisa geral
        self.search_input = self.create_text_input(
            hint_text="Pesquisar Extintores"
        )
        self.search_input.bind(text=self.search_extintores)

        # Tabela de Extintores
        self.table = self.create_table_layout()

        # Botão "Selecionar"
        self.select_button = Button(
            text="Selecionar",
            background_color=(0, 0.47, 0.75, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=50
        )
        self.select_button.bind(on_press=self.select_extintor)

        # Adiciona widgets ao layout
        layout.add_widget(self.search_input)
        layout.add_widget(self.search_codigo_barras_input)
        layout.add_widget(self.table)
        layout.add_widget(self.select_button)

    def create_text_input(self, hint_text):
        return TextInput(
            hint_text=hint_text,
            multiline=False,
            font_size=16,
            height=40,
            size_hint_y=None
        )

    def create_table_layout(self):
        table_layout = GridLayout(cols=6, spacing=5, size_hint_y=None)

        # Configuração do cabeçalho da tabela
        header_labels = ["Selecionar", "Código", "Localização", "Tipo", "Status do Extintor", "Cod. Barras"]
        for label in header_labels:
            header_label = Label(text=label, bold=True)
            table_layout.add_widget(header_label)

        return table_layout

    def select_extintor(self, instance):
        if self.selected_extintor is not None:
            # Passe o ID do extintor, não a instância do objeto Extintor
            self.callback(self.selected_extintor.id)
            self.dismiss()

    def go_back(self, instance):
        # Fecha a janela atual
        self.dismiss()

    def load_extintores(self):
        self.extintores = self.session.query(Extintor).all()

        if not self.extintores:
            return  # Não há extintores no banco de dados

        # Adiciona linhas à tabela
        for extintor in self.extintores:
            self.add_extintor_to_table(extintor)

    def add_extintor_to_table(self, extintor):
        checkbox = CheckBox()
        checkbox.bind(active=self.on_checkbox_active)
        self.table.add_widget(checkbox)

        self.table.add_widget(Label(text=str(extintor.id)))
        self.table.add_widget(Label(text=extintor.localizacao))
        self.table.add_widget(Label(text=extintor.tipo))
        self.table.add_widget(Label(text=extintor.status))
        self.table.add_widget(Label(text=extintor.codigo_barras))

    def search_extintores(self, instance, value):
        search_text = value.strip().lower()
        self.clear_and_add_header_to_table()

        # Adiciona linhas à tabela com base na pesquisa
        for extintor in self.extintores:
            if self.extintor_matches_search(extintor, search_text):
                self.add_extintor_to_table(extintor)

    def search_extintores_codigo_barras(self, instance, value):
        search_codigo_barras = value.strip().lower()
        self.clear_and_add_header_to_table()

        # Adiciona linhas à tabela com base na pesquisa por código de barras
        for extintor in self.extintores:
            if search_codigo_barras in extintor.codigo_barras.lower():
                self.add_extintor_to_table(extintor)

    def extintor_matches_search(self, extintor, search_text):
        return (
            search_text.isdigit() and search_text in str(extintor.id) or
            search_text in extintor.localizacao.lower() or
            search_text in extintor.tipo.lower() or
            search_text in extintor.status.lower() or
            search_text in extintor.codigo_barras.lower()
        )

    def clear_and_add_header_to_table(self):
        self.table.clear_widgets()

        # Adiciona o cabeçalho novamente
        header_labels = ["Selecionar", "Código", "Localização", "Tipo", "Status do Extintor", "Cod. Barras"]
        for label in header_labels:
            header_label = Label(text=label, bold=True)
            self.table.add_widget(header_label)

    def on_checkbox_active(self, instance, value):
        extintor_index = self.table.children.index(instance) // 6  # 6 é o número de colunas na tabela
        if value:
            # Define o extintor selecionado como aquele associado à checkbox
            self.selected_extintor = self.extintores[extintor_index]
        else:
            self.selected_extintor = None