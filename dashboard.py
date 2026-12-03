
import sys
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QGridLayout,
    QSizePolicy,
    QPlainTextEdit,
    QStackedWidget,
    QProgressBar
)

from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import (
    QPixmap,
    QPainter,
    QPen,
    QColor,
    QFont,
    QPainterPath
)

from camera_worker import CameraWorker
from system_monitor import SystemMonitor
from performance_monitor import PerformanceMonitor


# =====================================================
# PERFORMANCE GRAPH
# =====================================================

class PerformanceGraph(QWidget):

    def __init__(self, title, line_color, parent=None):
        super().__init__(parent)

        self.title = title
        self.line_color = QColor(line_color)
        self.data = []

        self.setMinimumHeight(185)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

    def set_data(self, values):
        self.data = list(values)
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        rect = self.rect()

        painter.fillRect(
            rect,
            QColor("#21191E")
        )

        # Chart title
        painter.setPen(QColor("#E8DDE1"))
        painter.setFont(
            QFont("Segoe UI", 10, QFont.Weight.Bold)
        )

        painter.drawText(
            16,
            23,
            self.title
        )

        current_value = (
            self.data[-1] if self.data else 0
        )

        painter.setPen(self.line_color)
        painter.setFont(
            QFont("Segoe UI", 11, QFont.Weight.Bold)
        )

        painter.drawText(
            rect.width() - 65,
            23,
            f"{current_value:.1f}%"
        )

        # Chart drawing area
        left = 42
        right = rect.width() - 16
        top = 42
        bottom = rect.height() - 25

        chart_width = right - left
        chart_height = bottom - top

        if chart_width <= 0 or chart_height <= 0:
            return

        # Horizontal grid and percentage labels
        painter.setFont(QFont("Segoe UI", 8))

        for value in [0, 25, 50, 75, 100]:

            y = bottom - (value / 100) * chart_height

            painter.setPen(
                QPen(QColor("#49323C"), 1)
            )

            painter.drawLine(
                left,
                int(y),
                right,
                int(y)
            )

            painter.setPen(QColor("#9B8991"))

            painter.drawText(
                4,
                int(y + 4),
                f"{value}"
            )

        # Vertical grid lines
        for index in range(5):

            x = left + (index / 4) * chart_width

            painter.setPen(
                QPen(QColor("#35252D"), 1)
            )

            painter.drawLine(
                int(x),
                top,
                int(x),
                bottom
            )

        if len(self.data) < 2:

            painter.setPen(QColor("#A99AA1"))

            painter.drawText(
                left + 10,
                top + 25,
                "Collecting performance history..."
            )

            return

        # Create graph path
        path = QPainterPath()

        for index, value in enumerate(self.data):

            x = left + (
                index / max(1, len(self.data) - 1)
            ) * chart_width

            safe_value = max(
                0,
                min(100, float(value))
            )

            y = bottom - (
                safe_value / 100
            ) * chart_height

            point = QPointF(x, y)

            if index == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)

        # Draw graph line
        painter.setPen(
            QPen(
                self.line_color,
                2.5,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin
            )
        )

        painter.drawPath(path)

        # Draw latest point
        last_x = left + chart_width

        last_y = bottom - (
            max(0, min(100, float(self.data[-1]))) / 100
        ) * chart_height

        painter.setBrush(self.line_color)
        painter.setPen(Qt.PenStyle.NoPen)

        painter.drawEllipse(
            QPointF(last_x, last_y),
            4,
            4
        )


# =====================================================
# MAIN DASHBOARD
# =====================================================

class AIRCTRLDashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AIRCTRL PRO")
        self.resize(1180, 780)
        self.setMinimumSize(920, 680)

        self.camera_worker = None
        self.current_frame_pixmap = None
        self.active_mode = None

        self.activity_log = None
        self.last_logged_gesture = ""
        self.last_logged_tracking_status = ""

        self.system_monitor = SystemMonitor()

        self.performance_monitor = PerformanceMonitor(
            history_limit=60
        )

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(
            self.update_system_monitor
        )

        self.setStyleSheet("""
            QMainWindow {
                background: #151114;
            }

            QWidget {
                color: #F1E9EC;
                font-family: "Segoe UI";
            }

            QFrame#TopBar {
                background: #1C171B;
                border-bottom: 1px solid #38232D;
            }

            QLabel#Logo {
                color: #F4E9ED;
                font-size: 23px;
                font-weight: 800;
                letter-spacing: 2px;
            }

            QLabel#BrandCaption {
                color: #95868D;
                font-size: 9px;
                letter-spacing: 2px;
            }

            QPushButton#NavButton {
                background: transparent;
                color: #AFA1A8;
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 10px 15px;
                font-size: 11px;
                font-weight: 600;
            }

            QPushButton#NavButton:hover {
                background: #30232A;
                color: #FFFFFF;
            }

            QPushButton#NavButton[active="true"] {
                background: #39232D;
                color: #E6B3C2;
                border: 1px solid #684052;
            }

            QLabel#PageTitle {
                color: #F5EDF0;
                font-size: 25px;
                font-weight: 700;
            }

            QLabel#PageSubtitle {
                color: #A99AA1;
                font-size: 11px;
            }

            QFrame#CameraCard {
                background: #100D10;
                border: 1px solid #62404E;
                border-radius: 15px;
            }

            QLabel#CameraLabel {
                color: #A99AA1;
                font-size: 13px;
                background: transparent;
            }

            QLabel#SmallLabel {
                color: #C38A9D;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QLabel#LiveStatus {
                color: #D9A1B2;
                font-size: 10px;
                font-weight: bold;
            }

            QLabel#CameraIndicator {
                color: #D9A1B2;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QFrame#ControlDock {
                background: #21191E;
                border: 1px solid #49323C;
                border-radius: 14px;
            }

            QPushButton#ModeButton {
                background: #2B2026;
                color: #D9CBD1;
                border: 1px solid #49323D;
                border-radius: 9px;
                padding: 13px 8px;
                font-size: 11px;
                font-weight: 600;
            }

            QPushButton#ModeButton:hover {
                background: #432B36;
                border: 1px solid #956075;
                color: #FFFFFF;
            }

            QPushButton#ModeButton:disabled {
                background: #211B1F;
                color: #6E6268;
                border: 1px solid #342A30;
            }

            QPushButton#ModeButton[active="true"] {
                background: #713C50;
                color: #FFFFFF;
                border: 1px solid #C08097;
            }

            QPushButton#StartButton {
                background: #91465F;
                color: white;
                border: 1px solid #AD637B;
                border-radius: 9px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton#StartButton:hover {
                background: #A95470;
                border: 1px solid #D18AA2;
            }

            QPushButton#StopButton {
                background: #2B2026;
                color: #E3BFCB;
                border: 1px solid #684151;
                border-radius: 9px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton#StopButton:hover {
                background: #4B2C39;
            }

            QLabel#FooterStatus {
                color: #B99AA5;
                font-size: 10px;
            }

            QFrame#InfoCard {
                background: #21191E;
                border: 1px solid #49323C;
                border-radius: 12px;
            }

            QLabel#MetricTitle {
                color: #B6A5AC;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QLabel#MetricValue {
                color: #E1A3B7;
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#MetricDetail {
                color: #A99AA0;
                font-size: 11px;
            }

            QPlainTextEdit#ActivityLog {
                background: #100D10;
                color: #D3C4CA;
                border: 1px solid #49323C;
                border-radius: 9px;
                padding: 12px;
                font-family: Consolas;
                font-size: 11px;
            }

            QPushButton#UtilityButton {
                background: #30232A;
                color: #E8DDE1;
                border: 1px solid #49323C;
                border-radius: 8px;
                padding: 9px 14px;
            }

            QPushButton#UtilityButton:hover {
                background: #49303B;
            }
        """)

        self.build_ui()
        self.update_system_monitor()
        self.monitor_timer.start(1000)

        self.log_activity("AIRCTRL PRO initialized")

    # =================================================
    # MAIN UI
    # =================================================

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setObjectName("TopBar")
        header.setFixedHeight(78)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(28, 8, 28, 8)

        brand = QVBoxLayout()
        brand.setSpacing(0)

        logo = QLabel("AIRCTRL PRO")
        logo.setObjectName("Logo")

        caption = QLabel("INTELLIGENT GESTURE INTERFACE")
        caption.setObjectName("BrandCaption")

        brand.addWidget(logo)
        brand.addWidget(caption)

        header_layout.addLayout(brand)
        header_layout.addStretch()

        self.nav_buttons = {}

        for name in ["Dashboard", "Activity", "System", "About"]:

            key = name.lower()

            button = QPushButton(name)
            button.setObjectName("NavButton")
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, page=key:
                self.show_page(page)
            )

            self.nav_buttons[key] = button
            header_layout.addWidget(button)

        root.addWidget(header)

        self.stack = QStackedWidget()

        self.pages = {
            "dashboard": self.build_dashboard_page(),
            "activity": self.build_activity_page(),
            "system": self.build_system_page(),
            "about": self.build_about_page()
        }

        for page in self.pages.values():
            self.stack.addWidget(page)

        root.addWidget(self.stack, 1)

        self.show_page("dashboard")

    # =================================================
    # DASHBOARD PAGE
    # =================================================

    def build_dashboard_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 20, 28, 17)
        layout.setSpacing(12)

        heading_row = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(3)

        title = QLabel("Control Studio")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "A more natural way to interact with your computer."
        )
        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(title)
        heading_group.addWidget(subtitle)

        heading_row.addLayout(heading_group)
        heading_row.addStretch()

        self.home_status = QLabel("STANDBY")
        self.home_status.setObjectName("LiveStatus")

        heading_row.addWidget(self.home_status)
        layout.addLayout(heading_row)

        # CAMERA CARD

        camera_card = QFrame()
        camera_card.setObjectName("CameraCard")
        camera_card.setMinimumHeight(300)

        camera_layout = QVBoxLayout(camera_card)
        camera_layout.setContentsMargins(14, 11, 14, 11)
        camera_layout.setSpacing(8)

        camera_header = QHBoxLayout()

        camera_title = QLabel("CAMERA FEED")
        camera_title.setObjectName("SmallLabel")

        self.camera_indicator = QLabel("OFFLINE")
        self.camera_indicator.setObjectName("CameraIndicator")

        camera_header.addWidget(camera_title)
        camera_header.addStretch()
        camera_header.addWidget(self.camera_indicator)

        camera_layout.addLayout(camera_header)

        self.camera_label = QLabel(
            "AIRCTRL PRO\n\n"
            "Press START SYSTEM to activate camera"
        )

        self.camera_label.setObjectName("CameraLabel")
        self.camera_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.camera_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Ignored
        )

        camera_layout.addWidget(self.camera_label, 1)
        layout.addWidget(camera_card, 1)

        # DETECTED GESTURE STRIP

        gesture_row = QHBoxLayout()

        gesture_title = QLabel("DETECTED GESTURE")
        gesture_title.setObjectName("SmallLabel")

        self.gesture_value = QLabel("WAITING")
        self.gesture_value.setObjectName("LiveStatus")

        gesture_row.addWidget(gesture_title)
        gesture_row.addStretch()
        gesture_row.addWidget(self.gesture_value)

        layout.addLayout(gesture_row)

        # CONTROL DOCK

        dock = QFrame()
        dock.setObjectName("ControlDock")

        dock_layout = QVBoxLayout(dock)
        dock_layout.setContentsMargins(13, 12, 13, 12)
        dock_layout.setSpacing(10)

        dock_header = QHBoxLayout()

        mode_title = QLabel("CONTROL MODES")
        mode_title.setObjectName("SmallLabel")

        dock_hint = QLabel("SELECT ONE MODE")
        dock_hint.setStyleSheet(
            "color: #897A81; font-size: 9px; letter-spacing: 1px;"
        )

        dock_header.addWidget(mode_title)
        dock_header.addStretch()
        dock_header.addWidget(dock_hint)

        dock_layout.addLayout(dock_header)

        mode_grid = QGridLayout()
        mode_grid.setSpacing(9)

        self.mouse_button = QPushButton("VIRTUAL MOUSE")
        self.volume_button = QPushButton("VOLUME")
        self.brightness_button = QPushButton("BRIGHTNESS")
        self.media_button = QPushButton("MEDIA")

        self.mode_buttons = {
            "mouse": self.mouse_button,
            "volume": self.volume_button,
            "brightness": self.brightness_button,
            "media": self.media_button
        }

        for button in self.mode_buttons.values():

            button.setObjectName("ModeButton")
            button.setMinimumHeight(46)
            button.setProperty("active", False)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.setEnabled(False)

        mode_grid.addWidget(self.mouse_button, 0, 0)
        mode_grid.addWidget(self.volume_button, 0, 1)
        mode_grid.addWidget(self.brightness_button, 0, 2)
        mode_grid.addWidget(self.media_button, 0, 3)

        dock_layout.addLayout(mode_grid)

        # START / STOP BUTTONS

        action_row = QHBoxLayout()
        action_row.setSpacing(9)

        self.start_button = QPushButton("START SYSTEM")
        self.start_button.setObjectName("StartButton")
        self.start_button.setMinimumHeight(43)

        self.stop_button = QPushButton("STOP SYSTEM")
        self.stop_button.setObjectName("StopButton")
        self.stop_button.setMinimumHeight(43)

        self.start_button.clicked.connect(self.start_system)
        self.stop_button.clicked.connect(self.stop_system)

        action_row.addWidget(self.start_button, 3)
        action_row.addWidget(self.stop_button, 1)

        dock_layout.addLayout(action_row)
        layout.addWidget(dock)

        # FOOTER

        self.status_label = QLabel("READY - SYSTEM STANDBY")
        self.status_label.setObjectName("FooterStatus")

        layout.addWidget(self.status_label)

        # MODE BUTTON CONNECTIONS

        self.mouse_button.clicked.connect(
            lambda: self.toggle_mode("mouse")
        )

        self.volume_button.clicked.connect(
            lambda: self.toggle_mode("volume")
        )

        self.brightness_button.clicked.connect(
            lambda: self.toggle_mode("brightness")
        )

        self.media_button.clicked.connect(
            lambda: self.toggle_mode("media")
        )

        return page

    # =================================================
    # ACTIVITY PAGE
    # =================================================

    def build_activity_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(14)

        heading_row = QHBoxLayout()
        heading_group = QVBoxLayout()

        title = QLabel("Activity History")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "System events and gesture activity."
        )
        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(title)
        heading_group.addWidget(subtitle)

        heading_row.addLayout(heading_group)
        heading_row.addStretch()

        clear_button = QPushButton("CLEAR HISTORY")
        clear_button.setObjectName("UtilityButton")
        clear_button.clicked.connect(self.clear_activity_log)

        heading_row.addWidget(clear_button)
        layout.addLayout(heading_row)

        self.activity_log = QPlainTextEdit()
        self.activity_log.setObjectName("ActivityLog")
        self.activity_log.setReadOnly(True)
        self.activity_log.setMaximumBlockCount(500)

        layout.addWidget(self.activity_log, 1)

        return page

    # =================================================
    # SYSTEM PAGE
    # =================================================

    def build_system_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 22, 30, 20)
        layout.setSpacing(12)

        title = QLabel("System Overview")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Real-time hardware performance and system information."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # INFORMATION CARDS

        grid = QGridLayout()
        grid.setSpacing(12)

        # RAM

        self.ram_value = QLabel("0.0%")
        self.ram_detail = QLabel("Memory usage")
        self.ram_status = QLabel("LOW USAGE")

        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        self.ram_bar.setValue(0)
        self.ram_bar.setTextVisible(False)

        # BATTERY

        self.battery_value = QLabel("N/A")
        self.battery_detail = QLabel("Battery unavailable")

        # OPERATING SYSTEM

        self.system_info_value = QLabel("Windows")
        self.system_info_detail = QLabel("Operating system")

        def create_card(
            name,
            value,
            detail,
            status=None,
            progress=None
        ):

            card = QFrame()
            card.setObjectName("InfoCard")
            card.setMinimumHeight(145)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(17, 13, 17, 13)
            card_layout.setSpacing(7)

            name_label = QLabel(name)
            name_label.setObjectName("MetricTitle")

            value.setObjectName("MetricValue")
            detail.setObjectName("MetricDetail")

            card_layout.addWidget(name_label)
            card_layout.addWidget(value)

            if progress is not None:

                progress.setFixedHeight(10)

                progress.setStyleSheet("""
                    QProgressBar {
                        background-color: #30232A;
                        border: none;
                        border-radius: 5px;
                    }

                    QProgressBar::chunk {
                        background-color: #B34B70;
                        border-radius: 5px;
                    }
                """)

                card_layout.addWidget(progress)

            if status is not None:

                status.setObjectName("MetricDetail")
                card_layout.addWidget(status)

            card_layout.addWidget(detail)
            card_layout.addStretch()

            return card

        # RAM CARD

        ram_card = create_card(
            "RAM USAGE",
            self.ram_value,
            self.ram_detail,
            self.ram_status,
            self.ram_bar
        )

        # BATTERY CARD

        battery_card = create_card(
            "BATTERY STATUS",
            self.battery_value,
            self.battery_detail
        )

        # SYSTEM CARD

        system_card = create_card(
            "OPERATING SYSTEM",
            self.system_info_value,
            self.system_info_detail
        )

        grid.addWidget(ram_card, 0, 0)
        grid.addWidget(battery_card, 0, 1)
        grid.addWidget(system_card, 1, 0, 1, 2)

        layout.addLayout(grid)

        # CPU PERFORMANCE HISTORY

        history_title = QLabel("CPU PERFORMANCE HISTORY")
        history_title.setObjectName("SmallLabel")

        layout.addWidget(history_title)

        self.cpu_graph = PerformanceGraph(
            "CPU HISTORY",
            "#E18AAA"
        )

        layout.addWidget(self.cpu_graph, 1)

        return page

    # =================================================
    # ABOUT PAGE
    # =================================================

    def build_about_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        title = QLabel("About AIRCTRL PRO")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Intelligent touchless computer interaction."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        card = QFrame()
        card.setObjectName("InfoCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(22, 20, 22, 20)
        card_layout.setSpacing(12)

        brand = QLabel("AIRCTRL PRO")
        brand.setObjectName("Logo")

        version = QLabel("VERSION 1.0")
        version.setObjectName("SmallLabel")

        description = QLabel(
            "AIRCTRL PRO combines computer vision, hand tracking "
            "and desktop automation to enable natural computer "
            "interaction through hand gestures."
        )

        description.setWordWrap(True)
        description.setStyleSheet(
            "color: #C8B9BF; font-size: 13px;"
        )

        card_layout.addWidget(brand)
        card_layout.addWidget(version)
        card_layout.addWidget(description)

        layout.addWidget(card)

        feature_title = QLabel("CONTROL CAPABILITIES")
        feature_title.setObjectName("SmallLabel")

        layout.addWidget(feature_title)

        features = [
            "Virtual Mouse - cursor movement and clicking",
            "Volume - gesture-based audio control",
            "Brightness - gesture-based display control",
            "Media - playback and track controls",
            "Hand Tracking - real-time gesture recognition",
            "Performance Monitoring - live CPU and RAM history"
        ]

        for feature in features:

            label = QLabel("-  " + feature)

            label.setStyleSheet(
                "color: #C8B9BF; padding: 5px;"
            )

            layout.addWidget(label)

        layout.addStretch()

        return page

    # =================================================
    # NAVIGATION
    # =================================================

    def show_page(self, name):

        self.stack.setCurrentWidget(self.pages[name])

        for key, button in self.nav_buttons.items():

            button.setProperty("active", key == name)

            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

    # =================================================
    # ACTIVITY LOG
    # =================================================

    def log_activity(self, message):

        if self.activity_log is None:
            return

        timestamp = datetime.now().strftime("%H:%M:%S")

        self.activity_log.appendPlainText(
            f"[{timestamp}] {message}"
        )

        scrollbar = self.activity_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_activity_log(self):

        self.activity_log.clear()
        self.log_activity("Activity history cleared")

    # =================================================
    # SYSTEM MONITOR
    # =================================================

    def update_system_monitor(self):

        try:

            performance = self.performance_monitor.collect_data()

            ram = self.system_monitor.get_ram_usage()
            battery = self.system_monitor.get_battery_status()
            info = self.system_monitor.get_system_info()

            # RAM USAGE

            ram_percent = performance["ram"]

            ram_progress = max(
                0,
                min(100, round(ram_percent))
            )

            self.ram_value.setText(
                f"{ram_percent:.1f}%"
            )

            self.ram_bar.setValue(ram_progress)

            self.ram_detail.setText(
                f"{ram['used']:.2f} / {ram['total']:.2f} GB"
            )

            if ram_percent < 50:
                self.ram_status.setText("LOW USAGE")

            elif ram_percent < 80:
                self.ram_status.setText("MODERATE USAGE")

            else:
                self.ram_status.setText("HIGH USAGE")

            # CPU GRAPH ONLY

            self.cpu_graph.set_data(
                performance["cpu_history"]
            )

            # BATTERY INFORMATION

            if battery["available"]:

                self.battery_value.setText(
                    f"{battery['percent']}%"
                )

                if battery["plugged"]:

                    self.battery_detail.setText(
                        "Charging"
                    )

                else:

                    self.battery_detail.setText(
                        "On battery"
                    )

            else:

                self.battery_value.setText("N/A")

                self.battery_detail.setText(
                    "Battery unavailable"
                )

            # OPERATING SYSTEM INFORMATION

            self.system_info_value.setText(
                info["system"]
            )

            self.system_info_detail.setText(
                info["release"]
            )

        except Exception as error:

            self.ram_value.setText("ERROR")
            self.battery_value.setText("ERROR")

            self.ram_status.setText("UNAVAILABLE")

            print("System monitor error:", error)

    # =================================================
    # MODE MANAGEMENT
    # =================================================

    def set_active_mode(self, mode):

        self.active_mode = mode

        original_names = {
            "mouse": "VIRTUAL MOUSE",
            "volume": "VOLUME",
            "brightness": "BRIGHTNESS",
            "media": "MEDIA"
        }

        for key, button in self.mode_buttons.items():

            active = key == mode

            button.setProperty("active", active)

            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

            button.setText(
                original_names[key] +
                ("  - ACTIVE" if active else "")
            )

    def toggle_mode(self, mode):

        if (
            self.camera_worker is None
            or not self.camera_worker.isRunning()
        ):
            return

        if self.active_mode == mode:

            self.disable_current_mode()
            return

        self.disable_current_mode()

        setters = {
            "mouse": self.camera_worker.set_mouse_enabled,
            "volume": self.camera_worker.set_volume_enabled,
            "brightness": self.camera_worker.set_brightness_enabled,
            "media": self.camera_worker.set_media_enabled
        }

        setters[mode](True)

        self.set_active_mode(mode)

        descriptions = {
            "mouse": "VIRTUAL MOUSE ENABLED",
            "volume": "VOLUME CONTROL ENABLED",
            "brightness": "BRIGHTNESS CONTROL ENABLED",
            "media": "MEDIA CONTROL ENABLED"
        }

        self.status_label.setText(descriptions[mode])

        self.log_activity(
            f"{mode.upper()} mode enabled"
        )

    def disable_current_mode(self):

        if self.camera_worker is None:
            return

        setters = {
            "mouse": self.camera_worker.set_mouse_enabled,
            "volume": self.camera_worker.set_volume_enabled,
            "brightness": self.camera_worker.set_brightness_enabled,
            "media": self.camera_worker.set_media_enabled
        }

        if self.active_mode in setters:

            setters[self.active_mode](False)

            self.log_activity(
                f"{self.active_mode.upper()} mode disabled"
            )

        self.set_active_mode(None)

    # =================================================
    # START SYSTEM
    # =================================================

    def start_system(self):

        if (
            self.camera_worker is not None
            and self.camera_worker.isRunning()
        ):

            self.status_label.setText(
                "SYSTEM IS ALREADY RUNNING"
            )
            return

        self.camera_label.setPixmap(QPixmap())
        self.camera_label.setText(
            "INITIALIZING CAMERA..."
        )

        self.current_frame_pixmap = None

        self.last_logged_tracking_status = ""
        self.last_logged_gesture = ""

        try:

            self.camera_worker = CameraWorker()

        except Exception as error:

            self.status_label.setText(
                f"INITIALIZATION FAILED: {error}"
            )

            self.home_status.setText("ERROR")
            self.camera_indicator.setText("ERROR")

            self.log_activity(
                f"Initialization failed: {error}"
            )

            return

        self.camera_worker.frame_ready.connect(
            self.update_camera_frame
        )

        self.camera_worker.tracking_status.connect(
            self.update_tracking_status
        )

        self.camera_worker.gesture_status.connect(
            self.update_gesture_status
        )

        self.camera_worker.error_occurred.connect(
            self.handle_camera_error
        )

        self.camera_worker.start()

        for button in self.mode_buttons.values():
            button.setEnabled(True)

        self.set_active_mode(None)

        self.camera_indicator.setText("STARTING")
        self.home_status.setText("STARTING")
        self.gesture_value.setText("WAITING")

        self.status_label.setText(
            "CAMERA INITIALIZING"
        )

        self.log_activity("System started")
        self.log_activity(
            "Camera initialization requested"
        )

    # =================================================
    # CAMERA FRAME
    # =================================================

    def update_camera_frame(self, image):

        self.current_frame_pixmap = QPixmap.fromImage(image)
        self.display_camera_frame()

        if self.camera_indicator.text() != "LIVE":

            self.camera_indicator.setText("LIVE")
            self.home_status.setText("LIVE")

            self.log_activity("Camera is online")

    def display_camera_frame(self):

        if self.current_frame_pixmap is None:
            return

        if self.camera_label.width() <= 0:
            return

        scaled = self.current_frame_pixmap.scaled(
            self.camera_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.camera_label.setPixmap(scaled)

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.display_camera_frame()

    # =================================================
    # TRACKING STATUS
    # =================================================

    def update_tracking_status(self, status):

        if status == "HAND DETECTED":

            self.gesture_value.setText("HAND DETECTED")
            self.status_label.setText(
                "HAND TRACKING ACTIVE"
            )

        elif status == "SEARCHING FOR HAND":

            self.gesture_value.setText(
                "NO HAND DETECTED"
            )

            self.status_label.setText(
                "SEARCHING FOR HAND"
            )

        elif status.startswith("VOLUME CONTROL:"):

            self.status_label.setText(status)

        elif status.startswith("BRIGHTNESS CONTROL:"):

            self.status_label.setText(status)

        elif status.startswith("MEDIA CONTROL:"):

            self.status_label.setText(status)

        elif status in [
            "MOUSE ACTIVE",
            "PINCH",
            "DRAGGING",
            "RIGHT CLICK"
        ]:

            self.status_label.setText(status)

        elif status == "CAMERA STOPPED":

            self.camera_indicator.setText("OFFLINE")
            self.home_status.setText("STANDBY")

        ignored_statuses = [
            "HAND DETECTED",
            "SEARCHING FOR HAND"
        ]

        if (
            status not in ignored_statuses
            and status != self.last_logged_tracking_status
        ):

            self.log_activity(status)
            self.last_logged_tracking_status = status

    # =================================================
    # GESTURE STATUS
    # =================================================

    def update_gesture_status(self, gesture):

        self.gesture_value.setText(gesture)

        if gesture in [
            "HAND DETECTED",
            "NO HAND DETECTED",
            "SEARCHING FOR HAND",
            "WAITING"
        ]:
            return

        if gesture != self.last_logged_gesture:

            self.log_activity(
                f"Gesture: {gesture}"
            )

            self.last_logged_gesture = gesture

    # =================================================
    # CAMERA ERROR
    # =================================================

    def handle_camera_error(self, message):

        self.status_label.setText(message)

        self.camera_indicator.setText("ERROR")
        self.home_status.setText("ERROR")
        self.gesture_value.setText("CAMERA ERROR")

        for button in self.mode_buttons.values():
            button.setEnabled(False)

        self.set_active_mode(None)

        self.log_activity(
            f"CAMERA ERROR: {message}"
        )

    # =================================================
    # STOP SYSTEM
    # =================================================

    def stop_system(self):

        if self.camera_worker is not None:

            if self.camera_worker.isRunning():
                self.camera_worker.stop()

            self.camera_worker = None

        self.active_mode = None
        self.set_active_mode(None)

        for button in self.mode_buttons.values():
            button.setEnabled(False)

        self.camera_label.clear()

        self.camera_label.setText(
            "AIRCTRL PRO\n\n"
            "Press START SYSTEM to activate camera"
        )

        self.current_frame_pixmap = None

        self.camera_indicator.setText("OFFLINE")
        self.home_status.setText("STANDBY")
        self.gesture_value.setText("WAITING")

        self.status_label.setText("SYSTEM STOPPED")

        self.last_logged_tracking_status = ""
        self.last_logged_gesture = ""

        self.log_activity("System stopped")

    # =================================================
    # CLOSE APPLICATION
    # =================================================

    def closeEvent(self, event):

        if self.monitor_timer.isActive():
            self.monitor_timer.stop()

        if self.camera_worker is not None:

            if self.camera_worker.isRunning():
                self.camera_worker.stop()

            self.camera_worker = None

        event.accept()


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = AIRCTRLDashboard()
    window.show()

    sys.exit(app.exec())
