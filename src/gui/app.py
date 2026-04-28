import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QProgressBar, QMessageBox, QComboBox, QLineEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QImageReader
from .workers import CryptoWorker
from src.utils.report import generate_report

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Image Encryption & Decryption")
        self.setMinimumSize(600, 500)
        self.setAcceptDrops(True)
        
        self.files_to_process = []
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Title
        title = QLabel("Drop Images Here OR")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 20px;")
        layout.addWidget(title)
        
        # Browse Button
        self.btn_browse = QPushButton("Browse Files")
        self.btn_browse.clicked.connect(self.browse_files)
        self.btn_browse.setMinimumHeight(40)
        layout.addWidget(self.btn_browse)
        
        # Preview Area
        self.lbl_preview = QLabel("No image selected")
        self.lbl_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_preview.setMinimumHeight(200)
        self.lbl_preview.setStyleSheet("border: 2px dashed #aaa; background-color: #2b2b2b; color: #ddd;")
        layout.addWidget(self.lbl_preview)
        
        # Options
        options_layout = QHBoxLayout()
        
        self.combo_algo = QComboBox()
        self.combo_algo.addItems(["AES-GCM", "ChaCha20"])
        options_layout.addWidget(QLabel("Algorithm:"))
        options_layout.addWidget(self.combo_algo)
        
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Enter Password")
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        options_layout.addWidget(QLabel("Password:"))
        options_layout.addWidget(self.txt_password)
        
        layout.addLayout(options_layout)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        self.btn_encrypt = QPushButton("Encrypt Image(s)")
        self.btn_encrypt.setMinimumHeight(50)
        self.btn_encrypt.setStyleSheet("""
            QPushButton {
                background-color: #d32f2f; color: white; font-weight: bold; font-size: 16px; border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
        """)
        self.btn_encrypt.clicked.connect(lambda: self.start_process('encrypt'))
        
        self.btn_decrypt = QPushButton("Decrypt Image(s)")
        self.btn_decrypt.setMinimumHeight(50)
        self.btn_decrypt.setStyleSheet("""
            QPushButton {
                background-color: #1976d2; color: white; font-weight: bold; font-size: 16px; border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #1565c0;
            }
        """)
        self.btn_decrypt.clicked.connect(lambda: self.start_process('decrypt'))
        
        btn_layout.addWidget(self.btn_encrypt)
        btn_layout.addWidget(self.btn_decrypt)
        layout.addLayout(btn_layout)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)
        
        central_widget.setLayout(layout)
        
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()
            
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        self.files_to_process = [u.toLocalFile() for u in urls]
        self.update_preview()
        
    def browse_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Images", "", "All Files (*)")
        if files:
            self.files_to_process = files
            self.update_preview()
            
    def update_preview(self):
        if not self.files_to_process:
            self.lbl_preview.setText("No image selected")
            return
            
        first_file = self.files_to_process[0]
        # try to show preview if it's an image
        reader = QImageReader(first_file)
        if reader.canRead():
            pixmap = QPixmap(first_file)
            pixmap = pixmap.scaled(self.lbl_preview.width() - 20, self.lbl_preview.height() - 20, Qt.AspectRatioMode.KeepAspectRatio)
            self.lbl_preview.setPixmap(pixmap)
        else:
            if len(self.files_to_process) > 1:
                self.lbl_preview.setText(f"{len(self.files_to_process)} files selected (Preview not available)")
            else:
                self.lbl_preview.setText(f"Selected: {os.path.basename(first_file)}")
                
    def start_process(self, action):
        if not self.files_to_process:
            QMessageBox.warning(self, "Warning", "Please select files first!")
            return
            
        password = self.txt_password.text()
        if not password:
            QMessageBox.warning(self, "Warning", "Please enter a password!")
            return
            
        out_dir = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if not out_dir:
            return
            
        algo = self.combo_algo.currentText()
        
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        
        # Disable UI
        self.btn_encrypt.setEnabled(False)
        self.btn_decrypt.setEnabled(False)
        
        self.worker = CryptoWorker(self.files_to_process, out_dir, password, action, algorithm=algo)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished_batch.connect(self.on_process_finished)
        self.worker.error.connect(self.on_process_error)
        self.worker.start()
        
    def update_progress(self, val):
        self.progress_bar.setValue(val)
        
    def on_process_finished(self, results):
        self.btn_encrypt.setEnabled(True)
        self.btn_decrypt.setEnabled(True)
        self.progress_bar.hide()
        
        # generate report in output dir of first processed file
        if results:
            out_dir = os.path.dirname(results[0].get('file', '.'))
            generate_report(results, report_path=os.path.join(out_dir, "gui_report.txt"))
            
        success_count = sum(1 for r in results if r['status'] == 'Success')
        QMessageBox.information(self, "Done", f"Processed {len(results)} files.\nSuccess: {success_count}\nReport generated in output directory.")
        
    def on_process_error(self, err):
        self.btn_encrypt.setEnabled(True)
        self.btn_decrypt.setEnabled(True)
        self.progress_bar.hide()
        QMessageBox.critical(self, "Error", f"An error occurred: {err}")
