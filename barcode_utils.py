# barcode_utils.py
import barcode
from barcode.writer import ImageWriter

def calcular_digito_control(ean12):
    suma_par = sum(int(ean12[i]) for i in range(1, 12, 2))
    suma_impar = sum(int(ean12[i]) for i in range(0, 12, 2))
    total = (suma_par * 3) + suma_impar
    return (10 - (total % 10)) % 10

def generar_ean13(producto_id, peso_kg, ruta_salida="codigo.png"):
    prefijo = "23"

    # Normalizar ID → solo dígitos, siempre 5
    codigo = ''.join(filter(str.isdigit, str(producto_id)))
    codigo = codigo[-5:].zfill(5)

    # Peso en gramos → SIEMPRE 5 dígitos
    peso_gramos = int(peso_kg * 1000)
    peso_str = str(peso_gramos).zfill(5)

    ean12 = prefijo + codigo + peso_str

    if len(ean12) != 12:
        raise ValueError(f"EAN12 inválido: {ean12} (len={len(ean12)})")

    digito = calcular_digito_control(ean12)
    ean13 = ean12 + str(digito)

    # Writer configurado
    writer = ImageWriter()
    writer.set_options({
        "module_width": 0.2,
        "module_height": 15.0,
        "font_size": 14,
        "text_distance": 1,
        "quiet_zone": 6.5,
        "background": "white",
        "foreground": "black",
        "write_text": True
    })

    # Crear el objeto EAN
    ean = barcode.get("ean13", ean13, writer=writer)

    # Guardar y obtener el nombre real del archivo
    filename = ean.save("codigo")

    return ean13, filename
