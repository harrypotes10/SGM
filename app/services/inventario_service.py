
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
    def crear_producto(datos):
        from app.models.producto import Producto

        codigo = datos.get("codigo")
        nombre = datos.get("nombre")
        categoria = datos.get("categoria", "Sin categoria")
        descripcion = datos.get("descripcion")
        precio_compra = datos.get("precio_compra")
        precio_venta = datos.get("precio_venta")
        stock_actual = datos.get("stock_actual", 0)
        stock_minimo = datos.get("stock_minimo", 0)
        estado = datos.get("estado", True)

        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El codigo es obligatorio")

        if InventarioRepository.obtener_producto_por_codigo(codigo.strip()):
            raise ValueError("Ya existe un producto con ese codigo")

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre es obligatorio")

        if precio_compra is None or precio_venta is None:
            raise ValueError("Los precios son obligatorios")

        try:
            precio_compra = float(precio_compra)
            precio_venta = float(precio_venta)
        except (TypeError, ValueError):
            raise ValueError("Los precios deben ser numericos")

        if precio_compra < 0 or precio_venta < 0:
            raise ValueError("Los precios no pueden ser negativos")

        if not isinstance(stock_actual, int) or isinstance(stock_actual, bool) or stock_actual < 0:
            raise ValueError("El stock actual debe ser un entero no negativo")

        if not isinstance(stock_minimo, int) or isinstance(stock_minimo, bool) or stock_minimo < 0:
            raise ValueError("El stock minimo debe ser un entero no negativo")

        if not isinstance(estado, bool):
            raise ValueError("El estado debe ser verdadero o falso")

        producto = Producto(
            codigo=codigo.strip(),
            nombre=nombre.strip(),
            categoria=categoria.strip() if isinstance(categoria, str) else "Sin categoria",
            descripcion=descripcion,
            precio_compra=precio_compra,
            precio_venta=precio_venta,
            stock_actual=stock_actual,
            stock_minimo=stock_minimo,
            estado=estado
        )

        try:
            InventarioRepository.agregar(producto)
            InventarioRepository.guardar()
            return producto
        except Exception:
            db.session.rollback()
            raise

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
    def actualizar_stock_minimo(producto_id, nuevo_minimo):
        if not isinstance(nuevo_minimo, int) or isinstance(nuevo_minimo, bool) or nuevo_minimo < 0:
            raise ValueError("El stock minimo debe ser un entero no negativo")

        producto = InventarioRepository.obtener_producto_por_id(producto_id)

        if not producto:
            raise LookupError("Producto no encontrado")

        producto.stock_minimo = nuevo_minimo
        InventarioRepository.guardar()

        return producto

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
