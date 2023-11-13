import requests, os, tempfile
from datetime import date, timedelta
from PyQt5.QtWidgets import (
    QPushButton, QLabel, QMessageBox, QVBoxLayout, 
    QWidget, QHBoxLayout, QDialog
)
from PyQt5 import QtCore, QtGui
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QSize
from PyQt5.QtGui import QIcon, QImage
from PyQt5 import QtGui
from Classes.Classes_Modelos import Registro

class Notificacoes(QDialog):
    def __init__(self, parent, session):
        super().__init__(parent)
        self.parent = parent
        self.session = session

        self.setWindowTitle("Street On Fire - Notificações de Manutenção")
        self.setGeometry(100, 100, 600, 400)
        self.setStyleSheet("background-color: #f66370;")
        self.notificacoes = []

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.bell_widget = BellWidget(self)
        self.layout.addWidget(self.bell_widget, 0, Qt.AlignHCenter | Qt.AlignVCenter)

        self.info_label = QLabel(self)
        self.layout.addWidget(self.info_label, 0, Qt.AlignHCenter | Qt.AlignBottom)
        self.info_label.setText("Clique no sino de notificação para ver as notificações.")

        self.mostrar_notificacoes = False

        self.bell_widget.notificationClicked.connect(self.toggle_notificacoes)
        icon_url = "https://cdn-icons-png.flaticon.com/128/6807/6807159.png"

        web_icon = self.download_web_icon(icon_url)
        if web_icon:
            self.setWindowIcon(web_icon)

    def download_web_icon(self, icon_url):
        try:
            temp_folder = os.path.join(tempfile.gettempdir(), "temp_icons")

            if not os.path.exists(temp_folder):
                os.makedirs(temp_folder)

            filename = os.path.join(temp_folder, os.path.basename(icon_url))

            response = requests.get(icon_url)

            if response.status_code == 200:
                with open(filename, "wb") as f:
                    f.write(response.content)

                icon = QIcon(filename)

                return icon

        except Exception as e:
            print(f"Erro ao baixar a imagem: {e}")

        return None
    
    def toggle_notificacoes(self):
        self.mostrar_notificacoes = not self.mostrar_notificacoes
        if self.mostrar_notificacoes:
            self.verificar_extintor()

    def mostrar_aviso(self, mensagem):
        aviso_label = QLabel(mensagem, self.central_widget)
        aviso_label.setAlignment(Qt.AlignCenter)
        aviso_label.setStyleSheet("background-color: #E0E0E0; border: 1px solid #000;")
        aviso_label.setMaximumHeight(60)
        aviso_label.setFont(QtGui.QFont("Arial", 8))

        self.layout.addWidget(aviso_label)

        timer = QTimer(self)
        timer.timeout.connect(lambda: self.remover_aviso(aviso_label, timer))
        timer.start(3000)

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

    def adicionar_caixa_notificacao(self, mensagem, botao_ignorar, limite=40):
        if len(self.notificacoes) >= limite:
            notificacao_antiga = self.notificacoes.pop(0)
            notificacao_antiga.deleteLater()

        caixa = QWidget()
        caixa_layout = QHBoxLayout(caixa)
        caixa.setMaximumHeight(40)
        caixa.setLayout(caixa_layout)

        label = QLabel(mensagem)
        label.setFont(QtGui.QFont("Arial", 8))

        botao_ignorar = QPushButton(botao_ignorar)
        botao_ignorar.clicked.connect(self.ignorar_notificacao)

        caixa.setStyleSheet("background-color: #F5A623; border: 1px solid #D89C36;")
        botao_ignorar.setStyleSheet("background-color: #FF0000; color: #FFFFFF;")

        caixa_layout.addWidget(label)
        caixa_layout.addWidget(botao_ignorar)

        self.layout.addWidget(caixa)

        self.notificacoes.append(caixa)

    def verificar_extintor(self):
        registros = self.session.query(Registro).filter(Registro.baixa == False).all()
        today = date.today()

        # Defina a data limite para vencer em 30 dias
        limite_vencimento = today + timedelta(days=30)

        for registro in registros:
            # Certifique-se de que a validade_manutencao não é None antes de verificar
            if registro.validade_manutencao is not None:
                # Calcule a diferença em dias entre a data de vencimento e a data atual
                dias_para_vencer = (registro.validade_manutencao - today).days

                if registro.validade_manutencao < today:
                    mensagem = f"Extintor localizado em {registro.localizacao} do tipo {registro.tipo} está vencido desde {registro.validade_manutencao}"
                    self.adicionar_caixa_notificacao(mensagem, "Ignorar")
                elif today < registro.validade_manutencao <= limite_vencimento:
                    mensagem = f"Extintor localizado em {registro.localizacao} do tipo {registro.tipo} vence em {registro.validade_manutencao}. Faltam aproximadamente {dias_para_vencer} dias."
                    self.adicionar_caixa_notificacao(mensagem, "Ignorar")

    def limpar_notificacoes(self):
        for i in reversed(range(self.layout.count())):
            widget = self.layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()

    def ignorar_notificacao(self):
        sender = self.sender()
        caixa = sender.parentWidget()
        caixa.deleteLater()

    def remover_aviso(self, aviso_label, timer):
        timer.stop()
        aviso_label.deleteLater()

class BellWidget(QWidget):
    notificationClicked = pyqtSignal()

    def __init__(self, parent=None):
        super(BellWidget, self).__init__(parent=parent)
        self.widget_layout = QVBoxLayout(self)

        self.n_notifications = 0

        self.icon_frame = QWidget(self)
        self.max_width = self.min_width = self.max_height = self.min_height = 75
        self.icon_frame.setMinimumSize(QSize(self.min_width, self.min_height))
        self.icon_frame.setMaximumSize(QSize(self.max_width, self.max_height))

        self.widget_layout.addWidget(self.icon_frame)

        self.icon_frame.mousePressEvent = self.emit_notificationClicked

    def emit_notificationClicked(self, event):
        self.notificationClicked.emit()


    @staticmethod
    def new_rect(from_rect: QtCore.QRect, topLeft_dx: int = 0, topLeft_dy: int = 0, w: int = 0, h: int = 0):
        _x = from_rect.topLeft().x() + int(topLeft_dx)
        _y = from_rect.topLeft().y() + int(topLeft_dy)

        _w = from_rect.width() + w
        _h = from_rect.height() + h
        return QtCore.QRect(_x, _y, _w, _h)

    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        painter = QtGui.QPainter()
        painter.begin(self)

        top_right = self.icon_frame.geometry().topRight()
        top_left = self.icon_frame.geometry().topLeft()
        bottom_right = self.icon_frame.geometry().bottomRight()

        adjustment = int(self.max_width * 0.2)  # 20% adjustment for notification count
        # --------- rect to hold image --------------------------
        image_rect = self.new_rect(QtCore.QRect(top_left, bottom_right), 0, 0, -adjustment, -adjustment)

        # --------- top-left position to write the text ----------
        text_top_ = top_right.y() + int(adjustment * 1.5)
        text_left_ = top_right.x() - int(adjustment * 2.2)
        text_top_left = QtCore.QPoint(text_left_, text_top_)

        # --------- create pen for font-color --------------------
        pen = QtGui.QPen()
        pen.setColor(Qt.white)  # red pen color
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)

        # -------------- font-size customizations for fitting "+" sign --------------
        font_size = 8  # default font-size
        if self.n_notifications >= 10:
            font_size -= 1
        if self.n_notifications >= 99:
            font_size -= 1

        # ------------ custom font for notification text ----------------------------
        notification_count_font = QtGui.QFont("sans-serif", font_size, 75)
        notification_count_font.setStyleHint(QtGui.QFont.SansSerif, QtGui.QFont.PreferAntialias)
        painter.setFont(notification_count_font)

        if self.n_notifications > 99:  # for more than 99 notifications, it'll show 99+ as notifications count
            notification_count_string = r"99+"
        else:
            notification_count_string = str(self.n_notifications)

        # Carregue a imagem da web
        image_url = "https://cdn-icons-png.flaticon.com/512/2478/2478142.png"
        response = requests.get(image_url)
        if response.status_code == 200:
            image_data = response.content
            image = QImage()
            image.loadFromData(image_data)
            painter.drawImage(image_rect, image)

        if self.n_notifications > 0:  # draw text iff notifications are more than 0
            painter.drawText(text_top_left, notification_count_string)  # show the notification string

        super(BellWidget, self).paintEvent(event)
        painter.end()

    def add_notification(self):
        self.n_notifications += 1

    def remove_notification(self):
        if self.n_notifications >= 0:
            self.n_notifications -= 1

    def wheelEvent(self, wheel_event: QtGui.QWheelEvent) -> None:
        dy = wheel_event.angleDelta().y()
        if 0 < self.n_notifications or (0 < dy):
            self.n_notifications += dy // 120
        super(BellWidget, self).wheelEvent(wheel_event)
        self.update()  # need to trigger paintEvent