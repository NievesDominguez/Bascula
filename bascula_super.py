from PySide6.QtWidgets import QApplication
from ui_main import BasculaUI
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = BasculaUI()
    ventana.show()
    sys.exit(app.exec())
