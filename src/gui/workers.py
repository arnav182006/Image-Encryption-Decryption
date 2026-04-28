from PyQt6.QtCore import QThread, pyqtSignal
from src.core.batch import process_batch, process_single_file
import os

class CryptoWorker(QThread):
    progress = pyqtSignal(int)
    finished_batch = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, file_paths, output_dir, password, action, algorithm):
        super().__init__()
        self.file_paths = file_paths
        self.output_dir = output_dir
        self.password = password
        self.action = action
        self.algorithm = algorithm

    def run(self):
        try:
            results = []
            total = len(self.file_paths)
            for i, fp in enumerate(self.file_paths):
                base_name = os.path.basename(fp)
                if self.action == 'encrypt':
                    out_name = f"{base_name}.enc"
                else:
                    out_name = base_name.replace(".enc", "") if base_name.endswith(".enc") else f"dec_{base_name}"
                    
                out_path = os.path.join(self.output_dir, out_name)
                # Ensure output directory exists
                os.makedirs(self.output_dir, exist_ok=True)
                
                res = process_single_file(fp, out_path, self.password, self.action, self.algorithm)
                results.append(res)
                
                # Emit progress
                self.progress.emit(int(((i + 1) / total) * 100))
                
            self.finished_batch.emit(results)
        except Exception as e:
            self.error.emit(str(e))
