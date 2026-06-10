#!/usr/bin/env python3
"""HDT TikTok Publisher — Desktop app for multi-user TikTok video posting."""

import sys
import os

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QComboBox, QFileDialog,
    QProgressBar, QGroupBox, QMessageBox, QStatusBar, QFrame,
    QSplitter, QListWidget, QListWidgetItem, QStyle,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap, QColor, QPalette, QAction

from tiktok_api import TikTokAPI
import config


class UploadWorker(QThread):
    """Background thread for video upload."""
    progress = pyqtSignal(str, int, str)  # stage, percent, message
    finished = pyqtSignal(str, str)  # publish_id, error

    def __init__(self, api, account, video_path, caption, privacy):
        super().__init__()
        self.api = api
        self.account = account
        self.video_path = video_path
        self.caption = caption
        self.privacy = privacy

    def run(self):
        publish_id, error = self.api.upload_video(
            self.account, self.video_path, self.caption, self.privacy,
            progress_callback=self._on_progress,
        )
        self.finished.emit(publish_id or "", error or "")

    def _on_progress(self, stage, percent, message):
        self.progress.emit(stage, percent, message)


class MainWindow(QMainWindow):
    """Main application window."""

    oauth_complete = pyqtSignal(str, str)  # account_name, error

    def __init__(self):
        super().__init__()
        self.api = TikTokAPI()
        self.upload_worker = None
        self.oauth_complete.connect(self._on_oauth_complete)

        self.setWindowTitle("HDT TikTok Publisher")
        self.setMinimumSize(800, 600)
        self.resize(900, 700)

        self._setup_ui()
        self._refresh_accounts()
        self._update_ui_state()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(16, 16, 16, 16)

        # ── Header ──
        header = QLabel("HDT TikTok Publisher")
        header.setFont(QFont("Helvetica Neue", 22, QFont.Weight.Bold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header)

        subtitle = QLabel("Publish videos to TikTok from multiple accounts")
        subtitle.setFont(QFont("Helvetica Neue", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666;")
        main_layout.addWidget(subtitle)

        # ── Accounts section ──
        accounts_group = QGroupBox("Accounts")
        accounts_layout = QVBoxLayout(accounts_group)

        # Account selector row
        acc_row = QHBoxLayout()
        acc_row.addWidget(QLabel("Active account:"))
        self.account_combo = QComboBox()
        self.account_combo.setMinimumWidth(250)
        self.account_combo.currentTextChanged.connect(self._update_ui_state)
        acc_row.addWidget(self.account_combo, 1)

        self.btn_add_account = QPushButton("+ Add Account")
        self.btn_add_account.clicked.connect(self._add_account)
        acc_row.addWidget(self.btn_add_account)

        self.btn_remove_account = QPushButton("Remove")
        self.btn_remove_account.clicked.connect(self._remove_account)
        acc_row.addWidget(self.btn_remove_account)

        accounts_layout.addLayout(acc_row)
        main_layout.addWidget(accounts_group)

        # ── Video section ──
        video_group = QGroupBox("Video")
        video_layout = QVBoxLayout(video_group)

        # File picker
        file_row = QHBoxLayout()
        file_row.addWidget(QLabel("File:"))
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: #999; padding: 4px;")
        file_row.addWidget(self.file_label, 1)
        self.btn_browse = QPushButton("Browse...")
        self.btn_browse.clicked.connect(self._browse_file)
        file_row.addWidget(self.btn_browse)
        video_layout.addLayout(file_row)

        # File info
        self.file_info_label = QLabel("")
        self.file_info_label.setStyleSheet("color: #666; font-size: 11px; padding-left: 40px;")
        video_layout.addWidget(self.file_info_label)

        main_layout.addWidget(video_group)

        # ── Post details ──
        post_group = QGroupBox("Post Details")
        post_layout = QVBoxLayout(post_group)

        # Caption
        post_layout.addWidget(QLabel("Caption:"))
        self.caption_edit = QTextEdit()
        self.caption_edit.setPlaceholderText(
            "Enter caption with #hashtags...\n\n"
            "Example:\n"
            "Himalayan Holy Temple retreat experience 🏔\n"
            "#meditation #retreat #himalaya #spirituality"
        )
        self.caption_edit.setMaximumHeight(120)
        self.caption_edit.textChanged.connect(self._update_char_count)
        post_layout.addWidget(self.caption_edit)

        # Char count
        caption_info = QHBoxLayout()
        self.char_count_label = QLabel("0 / 2200")
        self.char_count_label.setStyleSheet("color: #999; font-size: 11px;")
        caption_info.addStretch()
        caption_info.addWidget(self.char_count_label)
        post_layout.addLayout(caption_info)

        # Privacy
        privacy_row = QHBoxLayout()
        privacy_row.addWidget(QLabel("Privacy:"))
        self.privacy_combo = QComboBox()
        self.privacy_combo.addItems([
            "SELF_ONLY",
            "PUBLIC_TO_EVERYONE",
            "MUTUAL_FOLLOW_FRIENDS",
            "FOLLOWER_OF_CREATOR",
        ])
        privacy_row.addWidget(self.privacy_combo, 1)
        privacy_row.addStretch(2)
        post_layout.addLayout(privacy_row)

        main_layout.addWidget(post_group)

        # ── Progress ──
        progress_group = QGroupBox("Upload Progress")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel("Ready")
        self.progress_label.setStyleSheet("color: #666;")
        progress_layout.addWidget(self.progress_label)

        main_layout.addWidget(progress_group)

        # ── Publish button ──
        self.btn_publish = QPushButton("  Publish to TikTok  ")
        self.btn_publish.setFont(QFont("Helvetica Neue", 14, QFont.Weight.Bold))
        self.btn_publish.setMinimumHeight(48)
        self.btn_publish.setStyleSheet("""
            QPushButton {
                background-color: #fe2c55;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
            }
            QPushButton:hover {
                background-color: #e91e45;
            }
            QPushButton:disabled {
                background-color: #ccc;
                color: #999;
            }
        """)
        self.btn_publish.clicked.connect(self._publish)
        main_layout.addWidget(self.btn_publish)

        main_layout.addStretch()

        # ── Status bar ──
        self.statusBar().showMessage("Ready")

    # ── Account management ──

    def _refresh_accounts(self):
        self.account_combo.clear()
        accounts = self.api.get_accounts()
        if accounts:
            self.account_combo.addItems(accounts)
        else:
            self.account_combo.addItem("— No accounts connected —")

    def _add_account(self):
        if not config.CLIENT_KEY or not config.CLIENT_SECRET:
            QMessageBox.warning(
                self, "Configuration Required",
                "Please set CLIENT_KEY and CLIENT_SECRET in config.py\n"
                "Get them from https://developers.tiktok.com/"
            )
            return

        self.btn_add_account.setEnabled(False)
        self.btn_add_account.setText("Waiting for authorization...")
        self.statusBar().showMessage("Opening browser for TikTok authorization...")

        def on_complete(account_name, error):
            # Signal back to main thread
            self.oauth_complete.emit(account_name or "", error or "")

        self.api.start_oauth(callback=on_complete)

    def _on_oauth_complete(self, account_name, error):
        self.btn_add_account.setEnabled(True)
        self.btn_add_account.setText("+ Add Account")

        if error:
            QMessageBox.critical(self, "Authorization Failed", str(error))
            self.statusBar().showMessage("Authorization failed")
        else:
            self._refresh_accounts()
            # Select the new account
            idx = self.account_combo.findText(account_name)
            if idx >= 0:
                self.account_combo.setCurrentIndex(idx)
            self.statusBar().showMessage(f"Account '{account_name}' connected successfully")
            QMessageBox.information(self, "Success", f"Account '{account_name}' connected!")

    def _remove_account(self):
        account = self.account_combo.currentText()
        if not account or account.startswith("—"):
            return
        reply = QMessageBox.question(
            self, "Remove Account",
            f"Remove account '{account}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.api.remove_account(account)
            self._refresh_accounts()
            self.statusBar().showMessage(f"Account '{account}' removed")

    # ── File selection ──

    def _browse_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Video",
            os.path.expanduser("~"),
            "Video Files (*.mp4 *.mov *.avi *.mkv *.webm);;All Files (*)",
        )
        if path:
            self.selected_file = path
            name = os.path.basename(path)
            size_mb = os.path.getsize(path) / (1024 * 1024)
            self.file_label.setText(name)
            self.file_label.setStyleSheet("color: #333; padding: 4px; font-weight: bold;")
            self.file_info_label.setText(f"{size_mb:.1f} MB — {path}")
            self._update_ui_state()

    # ── Caption ──

    def _update_char_count(self):
        count = len(self.caption_edit.toPlainText())
        self.char_count_label.setText(f"{count} / {config.MAX_CAPTION_LENGTH}")
        if count > config.MAX_CAPTION_LENGTH:
            self.char_count_label.setStyleSheet("color: red; font-size: 11px;")
        else:
            self.char_count_label.setStyleSheet("color: #999; font-size: 11px;")

    # ── UI state ──

    def _update_ui_state(self):
        has_account = bool(self.api.get_accounts())
        has_file = hasattr(self, "selected_file") and self.selected_file
        not_uploading = self.upload_worker is None or not self.upload_worker.isRunning()

        self.btn_publish.setEnabled(has_account and has_file and not_uploading)
        self.btn_remove_account.setEnabled(has_account)

    # ── Publish ──

    def _publish(self):
        account = self.account_combo.currentText()
        if not account or account.startswith("—"):
            QMessageBox.warning(self, "No Account", "Please add a TikTok account first.")
            return

        if not hasattr(self, "selected_file") or not self.selected_file:
            QMessageBox.warning(self, "No Video", "Please select a video file.")
            return

        caption = self.caption_edit.toPlainText().strip()
        if not caption:
            QMessageBox.warning(self, "No Caption", "Please enter a caption.")
            return

        if len(caption) > config.MAX_CAPTION_LENGTH:
            QMessageBox.warning(self, "Caption Too Long",
                                f"Caption is {len(caption)} chars. Max is {config.MAX_CAPTION_LENGTH}.")
            return

        privacy = self.privacy_combo.currentText()

        # Confirm
        reply = QMessageBox.question(
            self, "Confirm Publish",
            f"Publish video to TikTok?\n\n"
            f"Account: {account}\n"
            f"File: {os.path.basename(self.selected_file)}\n"
            f"Privacy: {privacy}\n"
            f"Caption: {caption[:80]}...",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Start upload
        self.btn_publish.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Starting upload...")

        self.upload_worker = UploadWorker(
            self.api, account, self.selected_file, caption, privacy,
        )
        self.upload_worker.progress.connect(self._on_upload_progress)
        self.upload_worker.finished.connect(self._on_upload_finished)
        self.upload_worker.start()

    def _on_upload_progress(self, stage, percent, message):
        self.progress_bar.setValue(percent)
        self.progress_label.setText(message)
        self.statusBar().showMessage(f"{stage}: {message}")

    def _on_upload_finished(self, publish_id, error):
        self.upload_worker = None
        self._update_ui_state()

        if error:
            self.progress_bar.setValue(0)
            self.progress_label.setText(f"Failed: {error}")
            self.statusBar().showMessage("Upload failed")
            QMessageBox.critical(self, "Upload Failed", str(error))
        else:
            self.progress_bar.setValue(100)
            self.progress_label.setText(f"Published! ID: {publish_id}")
            self.statusBar().showMessage("Video published successfully!")
            QMessageBox.information(
                self, "Success",
                f"Video published to TikTok!\n\nPublish ID: {publish_id}",
            )


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("HDT TikTok Publisher")
    app.setStyle("Fusion")

    # Dark-ish modern palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(245, 245, 245))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(33, 33, 33))
    palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(240, 240, 240))
    palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(33, 33, 33))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(254, 44, 85))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
