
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
    QPlainTextEdit
)

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap

from camera_worker import CameraWorker
from system_monitor import SystemMonitor


class AIRCTRLDashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AIRCTRL PRO")
        self.resize(1200, 900)

        self.camera_worker = None
        self.last_logged_gesture = ""
        self.last_logged_tracking_status = ""
        self.activity_log = None

        # SYSTEM MONITORING
        self.system_monitor = SystemMonitor()
        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_system_monitor)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #0b1020;
            }

            QWidget {
                color: #e5e7eb;
                font-family: Segoe UI;
            }

            QFrame#Sidebar {
                background-color: #111827;
                border-right: 1px solid #253047;
            }

            QLabel#Logo {
                color: #22d3ee;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#Subtitle {
                color: #8492a6;
                font-size: 11px;
            }

            QPushButton {
                background-color: #182338;
                color: #dbeafe;
                border: 1px solid #26364f;
                border-radius: 8px;
                padding: 12px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #164e63;
                border: 1px solid #22d3ee;
            }

            QPushButton:disabled {
                color: #64748b;
                background-color: #111827;
            }

            QPushButton#StartButton {
                background-color: #0891b2;
                color: white;
                font-weight: bold;
                text-align: center;
            }

            QPushButton#StopButton {
                background-color: #991b1b;
                color: white;
                font-weight: bold;
                text-align: center;
            }

            QFrame#Card {
                background-color: #111c30;
                border: 1px solid #26364f;
                border-radius: 12px;
            }

            QLabel#CardTitle {
                color: #94a3b8;
                font-size: 12px;
            }

            QLabel#CardValue {
                color: #22d3ee;
                font-size: 22px;
                font-weight: bold;
            }

            QLabel#CardValue[status="online"] {
                color: #22c55e;
            }

            QLabel#CardValue[status="error"] {
                color: #ef4444;
            }

            QLabel#CardValue[status="warning"] {
                color: #f59e0b;
            }

            QFrame#Preview {
                background-color: #080d18;
                border: 1px solid #256477;
                border-radius: 12px;
            }

            QFrame#GesturePanel {
                background-color: #111c30;
                border: 1px solid #256477;
                border-radius: 12px;
            }

            QLabel#GestureTitle {
                color: #94a3b8;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#GestureValue {
                color: #22d3ee;
                font-size: 19px;
                font-weight: bold;
            }

            QFrame#MetricCard {
                background-color: #111c30;
                border: 1px solid #26364f;
                border-radius: 10px;
            }

            QLabel#MetricTitle {
                color: #94a3b8;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#MetricValue {
                color: #22d3ee;
                font-size: 20px;
                font-weight: bold;
            }

            QLabel#MetricDetail {
                color: #8492a6;
                font-size: 10px;
            }

            QFrame#ActivityPanel {
                background-color: #111c30;
                border: 1px solid #26364f;
                border-radius: 12px;
            }

            QLabel#ActivityTitle {
                color: #22d3ee;
                font-size: 13px;
                font-weight: bold;
            }

            QPlainTextEdit#ActivityLog {
                background-color: #080d18;
                color: #94a3b8;
                border: 1px solid #26364f;
                border-radius: 7px;
                padding: 8px;
                font-family: Consolas;
                font-size: 11px;
            }
        """)

        self.build_ui()

        # Update system metrics immediately, then every second.
        self.update_system_monitor()
        self.monitor_timer.start(1000)

        self.log_activity("AIRCTRL PRO dashboard initialized")

    # -------------------------------------------------
    # BUILD USER INTERFACE
    # -------------------------------------------------

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(20, 25, 20, 20)

        logo = QLabel("AIRCTRL PRO")
        logo.setObjectName("Logo")

        subtitle = QLabel("GESTURE CONTROL SYSTEM")
        subtitle.setObjectName("Subtitle")

        side_layout.addWidget(logo)
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(35)

        for item in [
            "Dashboard",
            "Virtual Mouse",
            "Volume Control",
            "Brightness",
            "Media Control",
            "Settings"
        ]:

            button = QPushButton(item)
            side_layout.addWidget(button)

        side_layout.addStretch()
        side_layout.addWidget(QLabel("AIRCTRL PRO | v1.0"))

        # MAIN CONTENT

        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 25, 30, 25)
        content_layout.setSpacing(14)

        heading = QLabel("System Dashboard")
        heading.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        description = QLabel(
            "Control your computer using intelligent hand gestures."
        )

        description.setStyleSheet("color: #94a3b8;")

        content_layout.addWidget(heading)
        content_layout.addWidget(description)

        # STATUS CARDS

        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.camera_value = QLabel("OFFLINE")
        self.tracking_value = QLabel("WAITING")
        self.mode_value = QLabel("NONE")
        self.system_value = QLabel("STANDBY")

        card_data = [
            ("CAMERA", self.camera_value),
            ("HAND TRACKING", self.tracking_value),
            ("ACTIVE MODE", self.mode_value),
            ("SYSTEM", self.system_value)
        ]

        for index, (title, value) in enumerate(card_data):

            card = QFrame()
            card.setObjectName("Card")

            card_layout = QVBoxLayout(card)

            title_label = QLabel(title)
            title_label.setObjectName("CardTitle")

            value.setObjectName("CardValue")

            card_layout.addWidget(title_label)
            card_layout.addWidget(value)

            cards_layout.addWidget(card, 0, index)

        content_layout.addLayout(cards_layout)

        # LIVE SYSTEM MONITORING CARDS

        monitor_layout = QHBoxLayout()
        monitor_layout.setSpacing(12)

        self.cpu_value = QLabel("0.0%")
        self.cpu_detail = QLabel("Processor utilization")

        self.ram_value = QLabel("0.0%")
        self.ram_detail = QLabel("0.00 / 0.00 GB")

        self.battery_value = QLabel("N/A")
        self.battery_detail = QLabel("Battery unavailable")

        metric_data = [
            ("CPU USAGE", self.cpu_value, self.cpu_detail),
            ("RAM USAGE", self.ram_value, self.ram_detail),
            ("BATTERY", self.battery_value, self.battery_detail),
        ]

        for title, value, detail in metric_data:

            metric_card = QFrame()
            metric_card.setObjectName("MetricCard")
            metric_card.setMinimumHeight(82)

            metric_card_layout = QVBoxLayout(metric_card)
            metric_card_layout.setContentsMargins(12, 8, 12, 8)
            metric_card_layout.setSpacing(2)

            title_label = QLabel(title)
            title_label.setObjectName("MetricTitle")
            value.setObjectName("MetricValue")
            detail.setObjectName("MetricDetail")

            metric_card_layout.addWidget(title_label)
            metric_card_layout.addWidget(value)
            metric_card_layout.addWidget(detail)

            monitor_layout.addWidget(metric_card)

        content_layout.addLayout(monitor_layout)

        # CAMERA PREVIEW

        preview = QFrame()
        preview.setObjectName("Preview")
        preview.setMinimumHeight(250)

        preview_layout = QVBoxLayout(preview)

        self.camera_label = QLabel(
            "CAMERA PREVIEW\n\nPress START SYSTEM to activate"
        )

        self.camera_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.camera_label.setStyleSheet(
            "color: #64748b; font-size: 16px;"
        )

        self.camera_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Ignored
        )

        preview_layout.addWidget(self.camera_label)
        content_layout.addWidget(preview, 1)

        # LIVE GESTURE PANEL

        gesture_panel = QFrame()
        gesture_panel.setObjectName("GesturePanel")
        gesture_panel.setMinimumHeight(75)

        gesture_layout = QVBoxLayout(gesture_panel)

        gesture_title = QLabel("LIVE GESTURE")
        gesture_title.setObjectName("GestureTitle")

        self.gesture_value = QLabel("SYSTEM INACTIVE")
        self.gesture_value.setObjectName("GestureValue")

        gesture_layout.addWidget(gesture_title)
        gesture_layout.addWidget(self.gesture_value)

        content_layout.addWidget(gesture_panel)

        # ACTIVITY LOG PANEL

        activity_panel = QFrame()
        activity_panel.setObjectName("ActivityPanel")
        activity_panel.setMinimumHeight(125)
        activity_panel.setMaximumHeight(150)

        activity_layout = QVBoxLayout(activity_panel)

        activity_title = QLabel("SYSTEM ACTIVITY LOG")
        activity_title.setObjectName("ActivityTitle")

        self.activity_log = QPlainTextEdit()
        self.activity_log.setObjectName("ActivityLog")
        self.activity_log.setReadOnly(True)
        self.activity_log.setPlaceholderText(
            "System events will appear here..."
        )
        self.activity_log.setMaximumBlockCount(200)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity_log)

        content_layout.addWidget(activity_panel)

        # CONTROL BUTTONS

        control_layout = QVBoxLayout()
        control_layout.setSpacing(10)

        # FIRST ROW

        top_controls = QHBoxLayout()

        start_button = QPushButton("START SYSTEM")
        stop_button = QPushButton("STOP SYSTEM")

        self.mouse_button = QPushButton(
            "ENABLE VIRTUAL MOUSE"
        )

        start_button.setObjectName("StartButton")
        stop_button.setObjectName("StopButton")

        start_button.clicked.connect(self.start_system)
        stop_button.clicked.connect(self.stop_system)

        top_controls.addWidget(start_button)
        top_controls.addWidget(stop_button)
        top_controls.addWidget(self.mouse_button)

        # SECOND ROW

        bottom_controls = QHBoxLayout()

        self.volume_button = QPushButton(
            "ENABLE VOLUME CONTROL"
        )

        self.brightness_button = QPushButton(
            "ENABLE BRIGHTNESS"
        )

        self.media_button = QPushButton(
            "ENABLE MEDIA CONTROL"
        )

        bottom_controls.addWidget(self.volume_button)
        bottom_controls.addWidget(self.brightness_button)
        bottom_controls.addWidget(self.media_button)

        # INITIAL BUTTON STATES

        self.mouse_button.setEnabled(False)
        self.volume_button.setEnabled(False)
        self.brightness_button.setEnabled(False)
        self.media_button.setEnabled(False)

        # CONNECT MODE BUTTONS

        self.mouse_button.clicked.connect(
            self.toggle_virtual_mouse
        )

        self.volume_button.clicked.connect(
            self.toggle_volume_control
        )

        self.brightness_button.clicked.connect(
            self.toggle_brightness_control
        )

        self.media_button.clicked.connect(
            self.toggle_media_control
        )

        control_layout.addLayout(top_controls)
        control_layout.addLayout(bottom_controls)

        content_layout.addLayout(control_layout)

        # STATUS MESSAGE

        self.status_label = QLabel("SYSTEM STANDBY — READY")

        self.status_label.setStyleSheet(
            "color: #22d3ee; padding: 8px;"
        )

        content_layout.addWidget(self.status_label)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

    # -------------------------------------------------
    # ACTIVITY LOG HELPER
    # -------------------------------------------------

    def log_activity(self, message):

        if self.activity_log is None:
            return

        timestamp = datetime.now().strftime("%H:%M:%S")

        self.activity_log.appendPlainText(
            f"[{timestamp}] {message}"
        )

        scrollbar = self.activity_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    # -------------------------------------------------
    # STATUS CARD HELPER
    # -------------------------------------------------

    def set_card_status(self, label, text, status="normal"):

        label.setText(text)
        label.setProperty("status", status)

        label.style().unpolish(label)
        label.style().polish(label)
        label.update()

    # -------------------------------------------------
    # LIVE SYSTEM MONITORING
    # -------------------------------------------------

    def update_system_monitor(self):

        try:
            cpu_usage = self.system_monitor.get_cpu_usage()
            ram_usage = self.system_monitor.get_ram_usage()
            battery_status = self.system_monitor.get_battery_status()

            self.cpu_value.setText(f"{cpu_usage:.1f}%")
            self.ram_value.setText(f"{ram_usage['percent']:.1f}%")

            self.ram_detail.setText(
                f"{ram_usage['used']:.2f} / {ram_usage['total']:.2f} GB"
            )

            if battery_status["available"]:

                self.battery_value.setText(
                    f"{battery_status['percent']}%"
                )

                power_state = (
                    "Charging" if battery_status["plugged"]
                    else "On battery"
                )

                self.battery_detail.setText(power_state)

            else:
                self.battery_value.setText("N/A")
                self.battery_detail.setText("Battery unavailable")

        except Exception:
            self.cpu_value.setText("ERROR")
            self.ram_value.setText("ERROR")
            self.battery_value.setText("ERROR")

    # -------------------------------------------------
    # ACTIVE MODE HIGHLIGHTING
    # -------------------------------------------------

    def highlight_mode(self, active_button):

        buttons = [
            self.mouse_button,
            self.volume_button,
            self.brightness_button,
            self.media_button
        ]

        for button in buttons:

            if button == active_button:

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #164e63;
                        color: #22d3ee;
                        border: 2px solid #22d3ee;
                        border-radius: 8px;
                        padding: 12px;
                        font-weight: bold;
                    }
                """)

            else:
                button.setStyleSheet("")

    # -------------------------------------------------
    # RESET MODE BUTTONS
    # -------------------------------------------------

    def reset_mode_buttons(self):

        self.mouse_button.setText("ENABLE VIRTUAL MOUSE")
        self.volume_button.setText("ENABLE VOLUME CONTROL")
        self.brightness_button.setText("ENABLE BRIGHTNESS")
        self.media_button.setText("ENABLE MEDIA CONTROL")

        self.highlight_mode(None)

    # -------------------------------------------------
    # START SYSTEM
    # -------------------------------------------------

    def start_system(self):

        if (
            self.camera_worker is not None
            and self.camera_worker.isRunning()
        ):

            self.status_label.setText(
                "CAMERA IS ALREADY RUNNING"
            )
            return

        self.camera_label.setText("Starting camera...")

        try:
            self.camera_worker = CameraWorker()

        except Exception as error:

            self.status_label.setText(
                f"Controller initialization failed: {error}"
            )

            self.set_card_status(
                self.system_value,
                "ERROR",
                "error"
            )

            self.log_activity(
                f"Controller initialization failed: {error}"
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

        self.mouse_button.setEnabled(True)
        self.volume_button.setEnabled(True)
        self.brightness_button.setEnabled(True)
        self.media_button.setEnabled(True)

        self.reset_mode_buttons()

        self.set_card_status(
            self.camera_value,
            "STARTING",
            "warning"
        )

        self.set_card_status(
            self.tracking_value,
            "WAITING",
            "warning"
        )

        self.set_card_status(
            self.system_value,
            "ACTIVE",
            "online"
        )

        self.mode_value.setText("TRACKING")
        self.gesture_value.setText("WAITING FOR HAND")

        self.status_label.setText(
            "SYSTEM STARTED — INITIALIZING CAMERA"
        )

        self.log_activity("System started")
        self.log_activity("Camera initialization requested")

    # -------------------------------------------------
    # CAMERA FRAME
    # -------------------------------------------------

    def update_camera_frame(self, image):

        pixmap = QPixmap.fromImage(image)

        scaled_pixmap = pixmap.scaled(
            self.camera_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.camera_label.setPixmap(scaled_pixmap)

        if self.camera_value.text() != "ONLINE":

            self.set_card_status(
                self.camera_value,
                "ONLINE",
                "online"
            )

            self.log_activity("Camera is online")

    # -------------------------------------------------
    # TRACKING STATUS
    # -------------------------------------------------

    def update_tracking_status(self, status):

        if status == "HAND DETECTED":

            self.set_card_status(
                self.tracking_value,
                "DETECTED",
                "online"
            )

            self.status_label.setText(
                "HAND DETECTED — TRACKING ACTIVE"
            )

        elif status == "SEARCHING FOR HAND":

            self.set_card_status(
                self.tracking_value,
                "SEARCHING",
                "warning"
            )

            self.status_label.setText(
                "CAMERA ACTIVE — SEARCHING FOR HAND"
            )

        elif status == "MOUSE ACTIVE":

            self.status_label.setText(
                "VIRTUAL MOUSE ACTIVE"
            )

        elif status == "PINCH":

            self.status_label.setText(
                "PINCH DETECTED"
            )

        elif status == "DRAGGING":

            self.status_label.setText(
                "DRAGGING — RELEASE PINCH TO DROP"
            )

        elif status == "RIGHT CLICK":

            self.status_label.setText(
                "RIGHT CLICK DETECTED"
            )

        elif status.startswith("VOLUME CONTROL:"):

            self.status_label.setText(status)

        elif status.startswith("BRIGHTNESS CONTROL:"):

            self.status_label.setText(status)

        elif status.startswith("MEDIA CONTROL:"):

            self.status_label.setText(status)

        self.tracking_value.setToolTip(status)

        # Avoid logging the same tracking status repeatedly.

        if status != self.last_logged_tracking_status:

            self.log_activity(status)
            self.last_logged_tracking_status = status

    # -------------------------------------------------
    # LIVE GESTURE UPDATE
    # -------------------------------------------------

    def update_gesture_status(self, gesture):

        self.gesture_value.setText(gesture)

        # Avoid repeated identical gesture entries.

        if gesture != self.last_logged_gesture:

            self.log_activity(
                f"Gesture detected: {gesture}"
            )

            self.last_logged_gesture = gesture

    # -------------------------------------------------
    # CAMERA ERROR
    # -------------------------------------------------

    def handle_camera_error(self, message):

        self.status_label.setText(message)

        self.set_card_status(
            self.camera_value,
            "ERROR",
            "error"
        )

        self.set_card_status(
            self.system_value,
            "ERROR",
            "error"
        )

        self.set_card_status(
            self.tracking_value,
            "UNAVAILABLE",
            "error"
        )

        self.gesture_value.setText("CAMERA ERROR")

        self.mouse_button.setEnabled(False)
        self.volume_button.setEnabled(False)
        self.brightness_button.setEnabled(False)
        self.media_button.setEnabled(False)

        self.reset_mode_buttons()

        self.mode_value.setText("NONE")

        self.log_activity(f"CAMERA ERROR: {message}")

    # -------------------------------------------------
    # VIRTUAL MOUSE
    # -------------------------------------------------

    def toggle_virtual_mouse(self):

        if (
            self.camera_worker is None
            or not self.camera_worker.isRunning()
        ):
            return

        if not self.camera_worker.mouse_enabled:

            self.camera_worker.set_mouse_enabled(True)

            self.mouse_button.setText(
                "DISABLE VIRTUAL MOUSE"
            )

            self.volume_button.setText(
                "ENABLE VOLUME CONTROL"
            )

            self.brightness_button.setText(
                "ENABLE BRIGHTNESS"
            )

            self.media_button.setText(
                "ENABLE MEDIA CONTROL"
            )

            self.mode_value.setText("VIRTUAL MOUSE")

            self.highlight_mode(self.mouse_button)

            self.status_label.setText(
                "VIRTUAL MOUSE ENABLED — MOVE YOUR INDEX FINGER"
            )

            self.log_activity("Virtual mouse enabled")

        else:

            self.camera_worker.set_mouse_enabled(False)

            self.mouse_button.setText(
                "ENABLE VIRTUAL MOUSE"
            )

            self.mode_value.setText("TRACKING")

            self.highlight_mode(None)

            self.status_label.setText(
                "VIRTUAL MOUSE DISABLED"
            )

            self.log_activity("Virtual mouse disabled")

    # -------------------------------------------------
    # VOLUME CONTROL
    # -------------------------------------------------

    def toggle_volume_control(self):

        if (
            self.camera_worker is None
            or not self.camera_worker.isRunning()
        ):
            return

        if not self.camera_worker.volume_enabled:

            self.camera_worker.set_volume_enabled(True)

            self.volume_button.setText(
                "DISABLE VOLUME CONTROL"
            )

            self.mouse_button.setText(
                "ENABLE VIRTUAL MOUSE"
            )

            self.brightness_button.setText(
                "ENABLE BRIGHTNESS"
            )

            self.media_button.setText(
                "ENABLE MEDIA CONTROL"
            )

            self.mode_value.setText("VOLUME CONTROL")

            self.highlight_mode(self.volume_button)

            self.status_label.setText(
                "VOLUME CONTROL ENABLED — MOVE THUMB AND INDEX FINGER"
            )

            self.log_activity("Volume control enabled")

        else:

            self.camera_worker.set_volume_enabled(False)

            self.volume_button.setText(
                "ENABLE VOLUME CONTROL"
            )

            self.mode_value.setText("TRACKING")

            self.highlight_mode(None)

            self.status_label.setText(
                "VOLUME CONTROL DISABLED"
            )

            self.log_activity("Volume control disabled")

    # -------------------------------------------------
    # BRIGHTNESS CONTROL
    # -------------------------------------------------

    def toggle_brightness_control(self):

        if (
            self.camera_worker is None
            or not self.camera_worker.isRunning()
        ):
            return

        if not self.camera_worker.brightness_enabled:

            self.camera_worker.set_brightness_enabled(True)

            self.brightness_button.setText(
                "DISABLE BRIGHTNESS"
            )

            self.mouse_button.setText(
                "ENABLE VIRTUAL MOUSE"
            )

            self.volume_button.setText(
                "ENABLE VOLUME CONTROL"
            )

            self.media_button.setText(
                "ENABLE MEDIA CONTROL"
            )

            self.mode_value.setText("BRIGHTNESS")

            self.highlight_mode(self.brightness_button)

            self.status_label.setText(
                "BRIGHTNESS ENABLED — MOVE THUMB AND INDEX FINGER"
            )

            self.log_activity("Brightness control enabled")

        else:

            self.camera_worker.set_brightness_enabled(False)

            self.brightness_button.setText(
                "ENABLE BRIGHTNESS"
            )

            self.mode_value.setText("TRACKING")

            self.highlight_mode(None)

            self.status_label.setText(
                "BRIGHTNESS CONTROL DISABLED"
            )

            self.log_activity("Brightness control disabled")

    # -------------------------------------------------
    # MEDIA CONTROL
    # -------------------------------------------------

    def toggle_media_control(self):

        if (
            self.camera_worker is None
            or not self.camera_worker.isRunning()
        ):
            return

        if not self.camera_worker.media_enabled:

            self.camera_worker.set_media_enabled(True)

            self.media_button.setText(
                "DISABLE MEDIA CONTROL"
            )

            self.mouse_button.setText(
                "ENABLE VIRTUAL MOUSE"
            )

            self.volume_button.setText(
                "ENABLE VOLUME CONTROL"
            )

            self.brightness_button.setText(
                "ENABLE BRIGHTNESS"
            )

            self.mode_value.setText("MEDIA CONTROL")

            self.highlight_mode(self.media_button)

            self.status_label.setText(
                "MEDIA CONTROL ENABLED — SHOW A HAND GESTURE"
            )

            self.log_activity("Media control enabled")

        else:

            self.camera_worker.set_media_enabled(False)

            self.media_button.setText(
                "ENABLE MEDIA CONTROL"
            )

            self.mode_value.setText("TRACKING")

            self.highlight_mode(None)

            self.status_label.setText(
                "MEDIA CONTROL DISABLED"
            )

            self.log_activity("Media control disabled")

    # -------------------------------------------------
    # STOP SYSTEM
    # -------------------------------------------------

    def stop_system(self):

        if self.camera_worker is not None:

            if self.camera_worker.isRunning():
                self.camera_worker.stop()

            self.camera_worker = None

        self.mouse_button.setEnabled(False)
        self.volume_button.setEnabled(False)
        self.brightness_button.setEnabled(False)
        self.media_button.setEnabled(False)

        self.reset_mode_buttons()

        self.camera_label.clear()

        self.camera_label.setText(
            "CAMERA STOPPED\n\nPress START SYSTEM to activate"
        )

        self.set_card_status(
            self.camera_value,
            "OFFLINE",
            "normal"
        )

        self.set_card_status(
            self.tracking_value,
            "WAITING",
            "normal"
        )

        self.mode_value.setText("NONE")

        self.set_card_status(
            self.system_value,
            "STANDBY",
            "normal"
        )

        self.gesture_value.setText("SYSTEM INACTIVE")

        self.status_label.setText("SYSTEM STOPPED")

        self.last_logged_tracking_status = ""
        self.last_logged_gesture = ""

        self.log_activity("System stopped")

    # -------------------------------------------------
    # CLOSE APPLICATION
    # -------------------------------------------------

    def closeEvent(self, event):

        if self.monitor_timer.isActive():
            self.monitor_timer.stop()

        if self.camera_worker is not None:

            if self.camera_worker.isRunning():
                self.camera_worker.stop()

            self.camera_worker = None

        event.accept()


# -------------------------------------------------
# APPLICATION ENTRY POINT
# -------------------------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = AIRCTRLDashboard()
    window.show()

    sys.exit(app.exec())
