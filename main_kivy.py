from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.checkbox import CheckBox
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from Classes.Classes_Modelos import Registro, ChecklistItem, Extintor
from Classes.Classes_Selecao_Kivy import SelecaoExtintoresKivy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

class RegistroChecklistApp(App):
    def build(self):
        self.extintor_codigo_input = TextInput(readonly=True, hint_text="Clique aqui e selecione o extintor.", size_hint=(0.8, None), height=30)
        self.tipo_input = TextInput(readonly=True, hint_text="Tipo do extintor escolhido.", size_hint=(0.8, None), height=30)
        self.localizacao_input = TextInput(readonly=True, hint_text="Localização do extintor escolhido.", size_hint=(0.8, None), height=30)
        self.status_input = TextInput(readonly=True, hint_text="Status do extintor escolhido.", size_hint=(0.8, None), height=30)
        self.responsavel_input = TextInput(readonly=True, hint_text="Selecione o Tec. Segurança ou Responsável.", size_hint=(0.8, None), height=30)

        # Área de checklist
        checklist_layout = GridLayout(cols=2, spacing=5, padding=10, size_hint=(0.8, None), height=100)
        self.checklist_inputs = {}

        checklist_items = [
            "Lacre", "Manômetro", "Suporte",
            "Identificação", "Bico/Difusor", "Suporte",
            "Localização", "Validade", "Alavanca/Pistola",
            "Reteste", "Extintor Desobstruído", "Fixação"
        ]

        for item in checklist_items:
            item_layout = BoxLayout(orientation='horizontal', spacing=5)

            label = Label(text=item, size_hint=(0.7, 1))
            checkbox = CheckBox(size_hint=(0.3, 1), height=20)  # Ajuste conforme necessário

            item_layout.add_widget(label)
            item_layout.add_widget(checkbox)

            self.checklist_inputs[item] = checkbox
            checklist_layout.add_widget(item_layout)
            
        # Botão de registro
        registrar_button = Button(text="Registrar Checklist", background_color=(0, 0.48, 1, 1), color=(1, 1, 1, 1), size_hint=(0.8, None), height=40)
        registrar_button.bind(on_press=self.registrar_checklist)

        # Adicionar widgets ao layout principal
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10, size_hint=(1, 1))
        self.add_input_pair(layout, "Extintor:", self.extintor_codigo_input)
        self.add_input_pair(layout, "Tipo de Extintor:", self.tipo_input)
        self.add_input_pair(layout, "Localização:", self.localizacao_input)
        self.add_input_pair(layout, "Status do Extintor:", self.status_input)
        self.add_input_pair(layout, "Tec. Segurança ou Responsável:", self.responsavel_input)

        scroll_view = ScrollView(size_hint=(0.8, None), height=100)
        scroll_view.add_widget(checklist_layout)
        self.add_input_pair(layout, "Checklist:", scroll_view)

        self.observacoes_input = TextInput(hint_text="Preencha as observações do checklist.", size_hint=(0.8, None), height=30)
        self.add_input_pair(layout, "Observações:", self.observacoes_input)

        layout.add_widget(registrar_button)

        # Adiciona um evento ao clicar no campo de extintor
        self.extintor_codigo_input.bind(on_touch_down=self.mostra_opcoes_extintores)

        try:
            # Criar a sessão
            engine = create_engine('sqlite:///Banco_Dados\\banco_Street_On_Fire.db')
            Session = sessionmaker(bind=engine)
            self.session = Session()

            # Restante do seu código...

            # Adiciona um evento ao clicar no campo de extintor
            self.extintor_codigo_input.bind(on_touch_down=self.mostra_opcoes_extintores)

        except Exception as e:
            print(f"Erro ao criar a sessão: {e}")
        finally:
            return layout

    def add_input_pair(self, layout, label_text, input_widget):
        input_pair_layout = BoxLayout(orientation='horizontal', spacing=5)
        label = Label(text=label_text, size_hint=(0.3, 1))
        input_pair_layout.add_widget(label)
        input_pair_layout.add_widget(input_widget)
        layout.add_widget(input_pair_layout)

    def atualizar_campos_extintor(self, extintor_codigo):
        # Recupere o extintor com base no código
        extintor = self.session.query(Extintor).filter(Extintor.id == int(extintor_codigo)).first()

        # Atualize os campos com os dados do extintor
        if extintor:
            self.extintor_codigo_input.text = str(extintor.id)
            self.tipo_input.text = extintor.tipo
            self.localizacao_input.text = extintor.localizacao
            self.status_input.text = extintor.status
        else:
            print("Aviso", "Extintor não encontrado.")

    def mostra_tela_principal(self):
        # Implemente a lógica para mostrar a tela principal aqui
        # Por exemplo, você pode criar uma instância da sua tela principal e exibi-la
        print("Método mostra_tela_principal chamado")

    def mostra_opcoes_extintores(self, instance, touch):
        if self.extintor_codigo_input.collide_point(*touch.pos):
            # Chama a janela de seleção de extintores
            selecao_extintores = SelecaoExtintoresKivy(self.session, self.atualizar_campos_extintor)
            selecao_extintores.open()  # Em vez de exec_(), use open() para janelas do Kivy

    def registrar_checklist(self, instance):
        extintor_codigo = self.extintor_codigo_input.text
        tipo_extintor = self.tipo_input.text
        localizacao_extintor = self.localizacao_input.text
        status_extintor = self.status_input.text
        responsavel = self.responsavel_input.text
        observacoes = self.observacoes_input.text

        try:
            # Criação de um registro
            registro = Registro(
                extintor_id=extintor_codigo,
                tipo=tipo_extintor,
                localizacao=localizacao_extintor,
                status_extintor=status_extintor,
                responsavel=responsavel,
                observacoes=observacoes,
                baixa=False
            )

            # Adiciona e confirma o registro na sessão
            self.session.add(registro)
            self.session.commit()

            # Adiciona os itens do checklist ao registro
            for item, checkbox in self.checklist_inputs.items():
                checklist_item = ChecklistItem(description=item, checked=checkbox.active)
                registro.checklist_items.append(checklist_item)

            # Confirma a sessão novamente para persistir os itens do checklist
            self.session.commit()

            # Limpa os campos após o registro bem-sucedido
            self.extintor_codigo_input.text = ""
            self.observacoes_input.text = ""
            self.tipo_input.text = ""
            self.localizacao_input.text = ""
            self.status_input.text = ""
            self.responsavel_input.text = ""

            print("Checklist registrado com sucesso!")

        except Exception as e:
            # Manipular exceções aqui
            print(f"Ocorreu um erro: {e}")

        finally:
            # Fechar a sessão
            self.session.close()

if __name__ == '__main__':
    RegistroChecklistApp().run()