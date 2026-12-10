
from app.models.venta import Venta
from app.models.detalle_venta import DetalleVenta
from app.models.pago import Pago
from app.models.ticket import Ticket
from app.models.factura import Factura
from app.models.sesion_caja import SesionCaja
from app.models.producto import Producto


class VentaRepository:

    @staticmethod
    def obtener_todas():
        return Venta.query.order_by(
            Venta.fecha.desc()
        ).all()

    @staticmethod
    def obtener_por_id(venta_id):
        return Venta.query.get(venta_id)

    @staticmethod
    def bloquear_venta(venta_id):
        return Venta.query.filter_by(id=venta_id).with_for_update().first()

    @staticmethod
    def obtener_factura(venta_id):
        return Factura.query.filter_by(venta_id=venta_id).first()

    @staticmethod
    def obtener_sesion_caja(sesion_caja_id):
        return SesionCaja.query.filter_by(
            id=sesion_caja_id
        ).with_for_update().first()

    @staticmethod
    def obtener_producto(producto_id):
        return Producto.query.filter_by(
            id=producto_id
        ).with_for_update().first()

    @staticmethod
    def obtener_detalles(venta_id):
        return DetalleVenta.query.filter_by(
            venta_id=venta_id
        ).all()

    @staticmethod
    def obtener_pago(venta_id):
        return Pago.query.filter_by(
            venta_id=venta_id
        ).first()

    @staticmethod
    def obtener_ticket(venta_id):
        return Ticket.query.filter_by(
            venta_id=venta_id
        ).first()

    @staticmethod
    def agregar(registro):
        from app import db
        db.session.add(registro)

    @staticmethod
    def guardar():
        from app import db
        db.session.commit()
