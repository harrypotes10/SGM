from app import db
from app.models.producto import Producto
from app.models.venta import Venta
from app.models.detalle_venta import DetalleVenta
from app.models.cliente import Cliente
from app.models.sesion_caja import SesionCaja
from app.models.movimiento_caja import MovimientoCaja
from app.models.pago import Pago
from sqlalchemy import func


class ReporteRepository:
    @staticmethod
    def inventario():
        return Producto.query.order_by(Producto.id).all()

    @staticmethod
    def ventas(inicio, fin, por_categoria=False):
        columnas = [Producto.categoria] if por_categoria else [Producto.id, Producto.nombre, Producto.categoria]
        return (db.session.query(*columnas, func.sum(DetalleVenta.cantidad), func.sum(DetalleVenta.subtotal))
                .select_from(DetalleVenta).join(Venta, DetalleVenta.venta_id == Venta.id)
                .join(Producto, DetalleVenta.producto_id == Producto.id)
                .filter(Venta.estado == 'Confirmada', Venta.fecha >= inicio, Venta.fecha < fin)
                .group_by(*columnas).order_by(*columnas).all())

    @staticmethod
    def clientes_frecuentes(inicio, fin):
        compras = func.count(Venta.id)
        return (db.session.query(Cliente.id, Cliente.identificacion, Cliente.nombre, compras, func.sum(Venta.total))
                .select_from(Cliente).join(Venta, Venta.cliente_id == Cliente.id)
                .filter(Venta.estado == 'Confirmada', Venta.fecha >= inicio, Venta.fecha < fin)
                .group_by(Cliente.id, Cliente.identificacion, Cliente.nombre)
                .order_by(compras.desc(), Cliente.id).all())

    @staticmethod
    def caja(sesion_id):
        return db.session.get(SesionCaja, sesion_id)

    @staticmethod
    def efectivo(sesion_id):
        return (db.session.query(func.coalesce(func.sum(Pago.importe), 0))
                .join(Venta, Pago.venta_id == Venta.id)
                .filter(Venta.sesion_caja_id == sesion_id, Venta.estado == 'Confirmada',
                        Pago.metodo_pago == 'Efectivo').scalar())

    @staticmethod
    def movimientos(sesion_id, tipo):
        return (db.session.query(func.coalesce(func.sum(MovimientoCaja.importe), 0))
                .filter_by(sesion_caja_id=sesion_id, tipo=tipo).scalar())
