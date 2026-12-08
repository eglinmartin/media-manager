from PyQt5.QtGui import QFont, QPixmap, QIcon
from PyQt5.QtWidgets import QSizePolicy, QHBoxLayout, QPushButton, QWidget, QVBoxLayout, QGridLayout, QLabel, QScrollArea
from PyQt5.QtCore import Qt, QSize, pyqtSignal

from constants import Colour
from handler import get_thumbnail
from widgets import Partition


class ClickableLabel(QLabel):
    clicked = pyqtSignal()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class SelectorItem(QWidget):
    def __init__(self, player, med_item, screen_scale):
        super().__init__()
        self.setStyleSheet(f"background-color: {Colour.GREY4.value}")
        self.player = player
        self.med_item = med_item
        self.height = int(64 / self.player.screen_scale)

        # Create vertical box
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Create image button
        # Create image button
        self.image_button = QPushButton()
        icon = self.player.thumb_cache.get(med_item.code)
        if icon is None:
            pixmap = get_thumbnail(self.player, med_item.code)
            if not pixmap.isNull():
                icon = QIcon(pixmap)
                self.player.thumb_cache[med_item.code] = icon
        if icon is not None:
            self.image_button.setIcon(icon)

        self.image_button.setStyleSheet(f"border: none;")
        self.image_button.clicked.connect(lambda: player.select_media(med_item.code))
        self.image_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.image_button.setCursor(Qt.PointingHandCursor)
        layout.addWidget(self.image_button, alignment=Qt.AlignTop)

        # Create the overlay image label
        self.overlay_label = QLabel(self)

        if med_item.archive:
            self.overlay_pixmap = QPixmap(fr"C:\Storage\Programming\ContentManager_V3\bin\overlay_archive.png")
            self.overlay_label.setPixmap(self.overlay_pixmap)

        else:
            if not med_item.tags:
                self.overlay_pixmap = QPixmap(fr"C:\Storage\Programming\ContentManager_V3\bin\overlay_notags.png")
                self.overlay_label.setPixmap(self.overlay_pixmap)

            elif int(med_item.favourite):
                self.overlay_pixmap = QPixmap(fr"C:\Storage\Programming\ContentManager_V3\bin\overlay_favourite.png")
                self.overlay_label.setPixmap(self.overlay_pixmap)
            else:
                self.overlay_pixmap = None
                self.overlay_label.setPixmap(QPixmap())

        self.overlay_label.setAlignment(Qt.AlignCenter)
        self.overlay_label.setStyleSheet("background: transparent;")
        self.overlay_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.overlay_label.raise_()

        # Create title label
        self.title_label = ClickableLabel(med_item.title)
        self.title_label.setStyleSheet(f"""
            QLabel {{color: {Colour.WHITE.value}; background-color: {Colour.GREY2.value}; padding: 5px;}}
            QLabel:hover {{color: {Colour.RED.value};}}
        """)
        self.title_label.clicked.connect(lambda: player.select_media(med_item.code))
        self.title_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.title_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.title_label.setCursor(Qt.PointingHandCursor)

        # Set font, font size and wrapping
        self.text_font = QFont("Bahnschrift Semibold", int(14 / screen_scale))
        self.title_label.setFont(self.text_font)
        self.title_label.setWordWrap(True)
        layout.addWidget(self.title_label, alignment=Qt.AlignTop)

        self.image_button.enterEvent = self.button_enter
        self.image_button.leaveEvent = self.button_leave

    def button_enter(self, event):
        self.title_label.setStyleSheet(f"""
            QLabel {{color: {Colour.RED.value}; background-color: {Colour.GREY2.value}; padding: 5px;}}
            QLabel:hover {{color: {Colour.RED.value};}}
        """)

    def button_leave(self, event):
        self.title_label.setStyleSheet(f"""
            QLabel {{color: {Colour.WHITE.value}; background-color: {Colour.GREY2.value}; padding: 5px;}}
            QLabel:hover {{color: {Colour.RED.value};}}
        """)

    def set_icon(self, code):
        thumb = get_thumbnail(self.player, code)
        if not thumb:
            self.image_button.setIcon(QIcon())
            return

        icon = QIcon(thumb)
        self.player.thumb_cache[code] = icon
        self.image_button.setIcon(icon)
        self.image_button.setIconSize(self.image_button.size())

    def resizeEvent(self, event):
        self.image_button.setFixedHeight(int(self.image_button.width() * 0.562))

        self.title_label.setFixedWidth(int(self.image_button.width()))
        self.title_label.setFixedHeight(self.height)

        self.setFixedHeight(int(self.image_button.width() * 0.562) + self.height)

        if self.overlay_pixmap:
            self.overlay_label.setFixedSize(self.image_button.size())
            scaled_pixmap = self.overlay_pixmap.scaled(self.image_button.width(), self.image_button.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.overlay_label.setPixmap(scaled_pixmap)


class SelectorPanel(Partition):
    def __init__(self, player):
        super().__init__(Colour.GREY4.value)
        self.player = player
        self.icon_cache = {}
        self.screen_scale = player.screen_scale

        self.num_columns = 3
        self.columns_spacing = {0: 80, 1: 80, 2: 50, 3: 40, 4: 35, 5: 31}

        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setAlignment(Qt.AlignTop)

        # Create scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.verticalScrollBar().setStyleSheet(f"""
            QScrollBar:vertical {{border: 1px solid {Colour.GREY4.value}; background: {Colour.GREY4.value}; width: 15px; margin: 0px 0px 0px 0px;}}
            QScrollBar::handle:vertical {{background: {Colour.GREY2.value}; min-height: 20px; border-radius: 7px;}}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{background: none; height: 0px;}}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{background: {Colour.GREY4.value};}}
        """)

        # Create outer container to allow widgets to top-align
        outer_container = QWidget()
        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)
        outer_layout.setAlignment(Qt.AlignTop)
        outer_container.setLayout(outer_layout)

        # Create inner container for grid layout
        content_widget = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(20)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        content_widget.setLayout(self.grid_layout)

        # Add content to outer container, and set container as scroll widget
        outer_layout.addWidget(content_widget)
        self.scroll_area.setWidget(outer_container)

        # For each media item, create a selector item element and add
        self.selector_buttons = []
        self.populate_selector()

        self.layout.addWidget(self.scroll_area)

    def populate_selector(self):
        for i in range(self.grid_layout.count()):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        self.selector_buttons = []

        for i, med_item in enumerate(self.player.filtered_media):
            button = SelectorItem(self.player, med_item, self.screen_scale)
            self.selector_buttons.append(button)
            self.grid_layout.addWidget(button, i // self.num_columns, i % self.num_columns)

        self.scroll_area.widget().updateGeometry()
        self.updateGeometry()

        self.adjust_buttons_sizes(self.num_columns)

    def switch_size(self):
        self.num_columns = {2: 3, 3: 4, 4: 2}[self.num_columns]
        self.populate_selector()

    def adjust_buttons_sizes(self, num_columns):
        for button in self.selector_buttons:
            w = int(self.width() / num_columns) - self.columns_spacing[num_columns]
            button.image_button.setIconSize(QSize(w, int(w * 0.562)))
            button.image_button.setMaximumSize(QSize(w, int(w * 0.562)))
