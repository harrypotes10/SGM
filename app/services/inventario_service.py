
from app import db
from app.repositories.inventario_repository import InventarioRepository
from app.models.movimiento_stock import MovimientoStock
from app.models.recepcion import Recepcion
from app.models.detalle_recepcion import DetalleRecepcion
from app.models.detalle_pedido import DetallePedido
from app.models.pedido import Pedido


class InventarioService:

    @staticmethod
    def obtener_productos():
        return InventarioRepository.obtener_productos()

    @staticmethod
    def obtener_producto_por_id(producto_id):
        producto = InventarioRepository.obtener_producto_por_id(producto_id)

        if producto is None:
            raise ValueError("Producto no encontrado")

        return producto

    @staticmethod
    def obtener_alertas_stock():
        return InventarioRepository.obtener_productos_stock_bajo()

    @staticmethod
    def obtener_movimientos(producto_id=None):
        if producto_id is not None:
            InventarioService.obtener_producto_por_id(producto_id)

        return InventarioRepository.obtener_movimientos(producto_id)

    @staticmethod
    def ajustar_stock(producto_id, cantidad, motivo, usuario_id):
        producto = InventarioService.obtener_producto_por_id(producto_id)

        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad == 0:
            raise ValueError("La cantidad debe ser un numero entero diferente de cero")

        if not motivo or not motivo.strip():
            raise ValueError("El motivo del ajuste es obligatorio")

        if not isinstance(usuario_id, int) or isinstance(usuario_id, bool):
            raise ValueError("El usuario es obligatorio")

        if cantidad < 0 and producto.stock_actual + cantidad < 0:
            raise ValueError("El ajuste no puede generar stock negativo")

        movimiento = MovimientoStock(
            producto_id=producto.id,
            tipo="Ajuste",
            cantidad=cantidad,
            motivo=motivo.strip(),
            usuario_id=usuario_id
        )

        try:
            producto.stock_actual += cantidad
            InventarioRepository.agregar(movimiento)
            InventarioRepository.guardar()
            return producto

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def recibir_mercaderia(pedido_id, detalle_pedido_id, cantidad, usuario_id, ubicacion=None):
        pedido = InventarioRepository.obtener_pedido_por_id(pedido_id)

        if pedido is None:
            raise ValueError("Pedido no encontrado")

        if pedido.estado == "Cancelado":
            raise ValueError("No se puede recibir mercaderia de un pedido cancelado")

        detalle = InventarioRepository.obtener_detalle_pedido(detalle_pedido_id)

        if detalle is None or detalle.pedido_id != pedido.id:
            raise ValueError("Detalle de pedido no encontrado")

        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
            raise ValueError("La cantidad recibida debe ser un entero positivo")

        if not isinstance(usuario_id, int) or isinstance(usuario_id, bool):
            raise ValueError("El usuario es obligatorio")

        if pedido.estado == "Recibido":
            raise ValueError("El pedido ya fue recibido completamente")

        pendiente = detalle.cantidad_solicitada - detalle.cantidad_recibida

        if cantidad > pendiente:
            raise ValueError("La cantidad recibida supera la cantidad pendiente")

        producto = InventarioService.obtener_producto_por_id(detalle.producto_id)

        try:
            recepcion = Recepcion(
                pedido_id=pedido.id,
                usuario_id=usuario_id
            )

            InventarioRepository.agregar(recepcion)
            db.session.flush()

            detalle_recepcion = DetalleRecepcion(
                recepcion_id=recepcion.id,
                detalle_pedido_id=detalle.id,
                cantidad=cantidad,
                ubicacion=ubicacion
            )

            detalle.cantidad_recibida += cantidad
            producto.stock_actual += cantidad

            InventarioRepository.agregar(detalle_recepcion)

            if all(
                d.cantidad_recibida == d.cantidad_solicitada
                for d in pedido.detalles
            ):
                pedido.estado = "Recibido"
            else:
                pedido.estado = "Pendiente"

            InventarioRepository.guardar()

            return recepcion

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def clasificar(producto_id, categoria):
        if not isinstance(categoria, str) or not categoria.strip() or len(categoria.strip()) > 100:
            raise ValueError("Categoria invalida")
        producto = InventarioRepository.obtener_producto_por_id(producto_id)
        if producto is None:
            raise LookupError("Producto no encontrado")
        producto.categoria = categoria.strip()
        try:
            InventarioRepository.guardar()
            return producto
        except Exception:
            db.session.rollback()
            raise
