# ui_main.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QGridLayout
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest

from firestore_client import FirestoreClient
from barcode_utils import generar_ean13


class ProductoWidget(QWidget):
    def __init__(self, producto, callback):
        super().__init__()
        self.producto = producto
        self.callback = callback

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Imagen
        self.label_imagen = QLabel("Cargando...")
        self.label_imagen.setFixedSize(120, 120)
        self.label_imagen.setAlignment(Qt.AlignCenter)
        self.label_imagen.setStyleSheet("background: #EEE; border: 1px solid #CCC;")
        layout.addWidget(self.label_imagen)

        # Nombre
        self.label_nombre = QLabel(producto["nombre"])
        self.label_nombre.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label_nombre)

        # Precio
        self.label_precio = QLabel(f"{producto['precio_kg']} €/kg")
        self.label_precio.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label_precio)

        # Cargar imagen desde URL (si existe)
        self.manager = QNetworkAccessManager()
        self.manager.finished.connect(self._imagen_cargada)

        url = producto.get("imagenUrl", None)
        if url:
            self.manager.get(QNetworkRequest(QUrl(url)))
        else:
            self.label_imagen.setText("Sin imagen")

        # Click
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        self.callback(self.producto)

    def _imagen_cargada(self, reply):
        data = reply.readAll()
        pixmap = QPixmap()
        pixmap.loadFromData(data)
        self.label_imagen.setPixmap(
            pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        )



class BasculaUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Báscula de supermercado")

        self.firestore = FirestoreClient()
        self.productos = self.firestore.obtener_productos_al_peso()

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label_titulo = QLabel("Selecciona un producto:")
        self.layout.addWidget(self.label_titulo)

        # Cuadrícula de productos
        self.grid = QGridLayout()
        self.layout.addLayout(self.grid)

        fila = 0
        col = 0

        for p in self.productos:
            widget = ProductoWidget(p, self.seleccionar_producto)
            self.grid.addWidget(widget, fila, col)

            col += 1
            if col == 3:  # 3 columnas
                col = 0
                fila += 1

        # Zona de peso
        self.label_peso = QLabel("")
        self.input_peso = QLineEdit()
        self.input_peso.setPlaceholderText("Introduce peso en kg (ej: 0.35)")
        self.btn_generar = QPushButton("Generar código")
        self.btn_generar.clicked.connect(self.generar_codigo)

        self.layout.addWidget(self.label_peso)
        self.layout.addWidget(self.input_peso)
        self.layout.addWidget(self.btn_generar)

        # Imagen del código
        self.label_codigo = QLabel("")
        self.label_codigo.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label_codigo)

        self.producto_seleccionado = None

    def seleccionar_producto(self, producto):
        self.producto_seleccionado = producto
        self.label_peso.setText(f"Producto seleccionado: {producto['nombre']}")

    def generar_codigo(self):
        if not self.producto_seleccionado:
            QMessageBox.warning(self, "Error", "Selecciona un producto primero")
            return

        try:
            peso = float(self.input_peso.text())
        except:
            QMessageBox.warning(self, "Error", "Peso inválido")
            return

        ean13, ruta = generar_ean13(self.producto_seleccionado["id"], peso)

        self.label_codigo.setPixmap(QPixmap(ruta))