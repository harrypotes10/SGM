
from app.models.producto import Producto
from app.models.movimiento_stock import MovimientoStock
from app.models.pedido import Pedido
from app.models.detalle_pedido import DetallePedido
from app.models.recepcion import Recepcion
from app.models.detalle_recepcion import DetalleRecepcion


class InventarioRepository:

    @staticmethod
    def obtener_productos():
        return Producto.query.all()

    @staticmethod
    def obtener_producto_por_id(producto_id):
        return Producto.query.get(producto_id)

    @staticmethod
    def obtener_producto_por_codigo(codigo):
        return Producto.query.filter_by(codigo=codigo).first()

    @staticmethod
    def obtener_productos_stock_bajo():
        return Producto.query.filter(
            Producto.stock_actual <= Producto.stock_minimo,
            Producto.estado == True
        ).all()

    @staticmethod
    def obtener_movimientos(producto_id=None):
        consulta = MovimientoStock.query

        if producto_id is not None:
            consulta = consulta.filter_by(producto_id=producto_id)

        return consulta.order_by(
            MovimientoStock.fecha.desc()
        ).all()

    @staticmethod
    def guardar():
        from app import db
        db.session.commit()

    @staticmethod
    def agregar(registro):
        from app import db
        db.session.add(registro)
    
    
    @staticmethod
    def obtener_pedido_por_id(pedido_id):
        return Pedido.query.get(pedido_id)

    @staticmethod
    def obtener_detalle_pedido(detalle_pedido_id):
        return DetallePedido.query.get(detalle_pedido_id)

    @staticmethod
    def obtener_recepciones(pedido_id):
        return Recepcion.query.filter_by(
            pedido_id=pedido_id
        ).order_by(Recepcion.fecha.desc()).all()

    @staticmethod
    def obtener_detalles_recepcion(recepcion_id):
        return DetalleRecepcion.query.filter_by(
            recepcion_id=recepcion_id
        ).all()
    