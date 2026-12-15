"""First AETHER desktop screen: local, read-only PC profile."""

from datetime import datetime

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from aether import __version__
from aether.config import Settings
from aether.contracts import SystemProfile
from aether.inventory import collect_profile
from aether.storage import ProfileStore


class InventoryWorker(QThread):
    """Collect and save a profile away from the UI thread."""

    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, store: ProfileStore) -> None:
        super().__init__()
        self.store = store

    def run(self) -> None:
        try:
            profile = collect_profile()
            self.store.save(profile)
        except Exception:
            self.failed.emit("AETHER could not refresh the profile. Your saved profile is unchanged.")
            return
        self.completed.emit(profile)


class ProfileCard(QFrame):
    def __init__(self, title: str, value: str = "—", detail: str = "") -> None:
        super().__init__()
        self.setObjectName("profileCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)
        self.title_label = QLabel(title.upper())
        self.title_label.setObjectName("cardTitle")
        self.value_label = QLabel(value)
        self.value_label.setObjectName("cardValue")
        self.value_label.setWordWrap(True)
        self.detail_label = QLabel(detail)
        self.detail_label.setObjectName("cardDetail")
        self.detail_label.setWordWrap(True)
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.detail_label)

    def set_content(self, value: str, detail: str = "") -> None:
        self.value_label.setText(value)
        self.detail_label.setText(detail)


class MainWindow(QMainWindow):
    def __init__(self, store: ProfileStore, settings: Settings) -> None:
        super().__init__()
        self.store = store
        self.settings = settings
        self.worker: InventoryWorker | None = None
        self.setWindowTitle("AETHER — PC Intelligence")
        self.resize(980, 680)
        self.setMinimumSize(760, 540)
        self._build_ui()
        self._apply_style()
        try:
            saved = self.store.latest()
        except Exception:
            saved = None
            self.status_label.setText("Could not read the saved profile. Try refreshing.")
        if saved:
            self.show_profile(saved)
        else:
            self.status_label.setText("No profile yet. Select Refresh profile to scan this PC.")

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(34, 28, 34, 26)
        outer.setSpacing(20)

        top = QHBoxLayout()
        brand = QVBoxLayout()
        eyebrow = QLabel("PERSONAL COMPUTER INTELLIGENCE")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("AETHER")
        title.setObjectName("mainTitle")
        subtitle = QLabel("Your computer, understood.")
        subtitle.setObjectName("subtitle")
        brand.addWidget(eyebrow)
        brand.addWidget(title)
        brand.addWidget(subtitle)
        top.addLayout(brand)
        top.addStretch(1)
        self.provider_badge = QLabel(f"LOCAL PROFILE  ·  PROVIDER: {self.settings.provider.upper()}")
        self.provider_badge.setObjectName("badge")
        self.provider_badge.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.provider_badge, alignment=Qt.AlignmentFlag.AlignRight)
        outer.addLayout(top)

        section_row = QHBoxLayout()
        section = QLabel("SYSTEM PROFILE")
        section.setObjectName("sectionTitle")
        section_row.addWidget(section)
        section_row.addStretch(1)
        self.refresh_button = QPushButton("Refresh profile")
        self.refresh_button.setObjectName("refreshButton")
        self.refresh_button.clicked.connect(self.refresh_profile)
        section_row.addWidget(self.refresh_button)
        outer.addLayout(section_row)

        cards = QGridLayout()
        cards.setHorizontalSpacing(14)
        cards.setVerticalSpacing(14)
        self.platform_card = ProfileCard("Operating system")
        self.cpu_card = ProfileCard("Processor")
        self.memory_card = ProfileCard("Installed memory")
        self.storage_card = ProfileCard("System storage")
        cards.addWidget(self.platform_card, 0, 0)
        cards.addWidget(self.cpu_card, 0, 1)
        cards.addWidget(self.memory_card, 1, 0)
        cards.addWidget(self.storage_card, 1, 1)
        outer.addLayout(cards)

        info = QFrame()
        info.setObjectName("infoPanel")
        info_layout = QVBoxLayout(info)
        info_layout.setContentsMargins(18, 14, 18, 14)
        info_layout.setSpacing(7)
        info_title = QLabel("A PRIVATE, READ-ONLY START")
        info_title.setObjectName("infoTitle")
        info_copy = QLabel(
            "This first screen reads a small set of system facts and stores the profile on this device. "
            "It does not send data online or change your computer."
        )
        info_copy.setObjectName("infoCopy")
        info_copy.setWordWrap(True)
        info_layout.addWidget(info_title)
        info_layout.addWidget(info_copy)
        outer.addWidget(info)
        outer.addStretch(1)

        footer = QHBoxLayout()
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("status")
        self.timestamp_label = QLabel(f"AETHER {__version__}")
        self.timestamp_label.setObjectName("timestamp")
        footer.addWidget(self.status_label)
        footer.addStretch(1)
        footer.addWidget(self.timestamp_label)
        outer.addLayout(footer)
        self.setCentralWidget(root)

    def _apply_style(self) -> None:
        self.setStyleSheet("""
            QWidget#root { background: #0b1017; color: #e7edf5; }
            QLabel { color: #e7edf5; }
            QLabel#eyebrow { color: #57d7d0; font-size: 10px; font-weight: 700; letter-spacing: 2px; }
            QLabel#mainTitle { font-size: 35px; font-weight: 800; letter-spacing: 3px; }
            QLabel#subtitle { color: #98a8bb; font-size: 14px; }
            QLabel#badge { color: #91e7dc; background: #102a2c; border: 1px solid #24585a;
                border-radius: 12px; padding: 9px 13px; font-size: 10px; font-weight: 700; }
            QLabel#sectionTitle { color: #c8d4e3; font-size: 13px; font-weight: 700; letter-spacing: 1px; }
            QFrame#profileCard, QFrame#infoPanel { background: #111a25; border: 1px solid #233244; border-radius: 12px; }
            QLabel#cardTitle, QLabel#infoTitle { color: #8fa3ba; font-size: 10px; font-weight: 700; letter-spacing: 1px; }
            QLabel#cardValue { color: #eff7ff; font-size: 19px; font-weight: 600; }
            QLabel#cardDetail, QLabel#infoCopy { color: #94a5b9; font-size: 12px; }
            QLabel#status { color: #70d5ca; font-size: 12px; }
            QLabel#timestamp { color: #75869a; font-size: 11px; }
            QPushButton#refreshButton { color: #071417; background: #64d9cf; border: 0;
                border-radius: 8px; padding: 10px 16px; font-weight: 700; }
            QPushButton#refreshButton:hover { background: #8be8df; }
            QPushButton#refreshButton:disabled { color: #83949a; background: #26353a; }
        """)

    def refresh_profile(self) -> None:
        if self.worker and self.worker.isRunning():
            return
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Scanning…")
        self.status_label.setText("Reading system facts locally…")
        self.worker = InventoryWorker(self.store)
        self.worker.completed.connect(self._on_profile)
        self.worker.failed.connect(self._on_failure)
        self.worker.finished.connect(self._on_worker_finished)
        self.worker.start()

    def _on_profile(self, profile: SystemProfile) -> None:
        self.show_profile(profile)
        self.status_label.setText("Profile refreshed and saved on this device.")

    def _on_failure(self, message: str) -> None:
        self.status_label.setText(message)

    def _on_worker_finished(self) -> None:
        self.refresh_button.setEnabled(True)
        self.refresh_button.setText("Refresh profile")

    def show_profile(self, profile: SystemProfile) -> None:
        platform_detail = profile.platform.architecture
        if profile.platform.build:
            platform_detail += f" · build {profile.platform.build}"
        self.platform_card.set_content(
            f"{profile.platform.family.title()} {profile.platform.version}", platform_detail
        )
        self.cpu_card.set_content(
            profile.cpu.name or "Unknown processor",
            f"{profile.cpu.logical_cores or 'Unknown'} logical cores",
        )
        memory = self._format_bytes(profile.memory.total_bytes)
        self.memory_card.set_content(memory, "Installed physical memory")
        if profile.volumes:
            volume = profile.volumes[0]
            self.storage_card.set_content(
                self._format_bytes(volume.total_bytes),
                f"{self._format_bytes(volume.free_bytes)} free on system drive",
            )
        else:
            self.storage_card.set_content("Unavailable", "System drive information could not be read")
        collected = datetime.fromisoformat(profile.collected_at).astimezone().strftime("%b %d, %Y · %H:%M")
        self.timestamp_label.setText(f"PROFILE UPDATED {collected}")

    @staticmethod
    def _format_bytes(value: int | None) -> str:
        if value is None:
            return "Unavailable"
        size = float(value)
        for unit in ("B", "KB", "GB", "TB"):
            if size < 1000 or unit == "TB":
                return f"{size:,.0f} {unit}" if unit == "B" else f"{size:,.1f} {unit}"
            size /= 1000
        return f"{size:,.1f} TB"
