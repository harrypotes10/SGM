"""Generacion de etiquetas de inventario RF-09, sin modificar existencias."""
from io import BytesIO
from decimal import Decimal
from reportlab.graphics.barcode.code128 import Code128
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from app.repositories.inventario_repository import InventarioRepository


def generar_etiqueta_pdf(nombre, precio, codigo):
    # Code 128 representa ASCII. No permitir que se altere silenciosamente el codigo.
    if not isinstance(codigo, str) or not codigo.strip() or any(
        not 32 <= ord(c) <= 126 for c in codigo
    ):
        raise ValueError('El codigo del producto no es compatible con Code 128.')
    precio = Decimal(str(precio))
    if not precio.is_finite() or precio < 0:
        raise ValueError('Precio del producto invalido.')
    barras = Code128(codigo, barWidth=0.33 * mm, barHeight=19 * mm, quiet=True)
    margen = 5 * mm
    # Ajustar el ancho al codigo para conservar el grosor de las barras y zonas blancas.
    ancho = max(80 * mm, barras.width + 2 * margen,
                stringWidth(codigo, 'Helvetica', 10) + 2 * margen)
    lineas, linea = [], ''
    for caracter in str(nombre):
        if caracter in '\r\n\t':
            caracter = ' '
        if linea and stringWidth(linea + caracter, 'Helvetica-Bold', 13) > ancho - 2 * margen:
            lineas.append(linea)
            linea = ''
        linea += caracter
    if linea:
        lineas.append(linea)
    alto = max(55 * mm, 47 * mm + 15 * len(lineas))
    salida = BytesIO()
    pdf = canvas.Canvas(salida, pagesize=(ancho, alto))
    pdf.setTitle('Etiqueta de producto SGM')
    pdf.setFont('Helvetica', 9)
    pdf.drawCentredString(ancho / 2, alto - 6 * mm, 'SGM - Etiqueta de producto')
    pdf.setFont('Helvetica-Bold', 13)
    y = alto - 13 * mm
    for linea in lineas:
        pdf.drawCentredString(ancho / 2, y, linea)
        y -= 15
    pdf.setFont('Helvetica-Bold', 18)
    pdf.drawCentredString(ancho / 2, y - 4 * mm, f'USD {precio:.2f}')
    barras.drawOn(pdf, (ancho - barras.width) / 2, 10 * mm)
    pdf.setFont('Helvetica', 10)
    pdf.drawCentredString(ancho / 2, 5 * mm, codigo)
    pdf.showPage()
    pdf.save()
    salida.seek(0)
    return salida


class EtiquetaService:
    @staticmethod
    def generar(producto_id):
        producto = InventarioRepository.obtener_producto_por_id(producto_id)
        if producto is None:
            raise LookupError('Producto no encontrado.')
        if not producto.estado:
            raise ValueError('El producto esta inactivo.')
        return generar_etiqueta_pdf(producto.nombre, producto.precio_venta, producto.codigo)
