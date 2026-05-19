# Nama  : [Nama Mahasiswa]
# NIM   : [NIM Mahasiswa]
# Kelas : [Kelas]

import sys
import os

from PySide6.QtWidgets import QApplication, QMessageBox

from dashboard_window import DashboardWindow

CSV_PATH = "Superstore.csv"


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("Superstore Sales Dashboard")

    if not os.path.isfile(CSV_PATH):
        msg = QMessageBox()
        msg.setWindowTitle("File CSV Tidak Ditemukan")
        msg.setIcon(QMessageBox.Warning)
        msg.setText(
            f"File <b>'{CSV_PATH}'</b> tidak ditemukan.\n\n"
            "1. Download dataset dari Kaggle:\n"
            "   https://www.kaggle.com/datasets/ishanshrivastava28/superstore-sales\n\n"
            "2. Letakkan file CSV di folder yang sama dengan main.py\n\n"
            "3. Sesuaikan CSV_PATH di main.py jika nama file berbeda\n\n"
            "4. Jalankan kembali program ini."
        )
        msg.exec()
        sys.exit(1)

    window = DashboardWindow(CSV_PATH)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()