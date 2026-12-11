
from decimal import Decimal

from app.models.pedido import Pedido
from app.models.detalle_pedido import DetallePedido
from app.models.proveedor import Proveedor
from app.models.producto import Producto

from app.repositories.pedido_repository import PedidoRepository


class PedidoService:


    @staticmethod
    def obtener_por_proveedor_y_fechas(
        proveedor_id,
        fecha_inicio,
        fecha_fin
    ):
        if not isinstance(proveedor_id, int) or isinstance(proveedor_id, bool):
            raise ValueError("El proveedor es obligatorio")

        proveedor = Proveedor.query.get(proveedor_id)

        if proveedor is None:
            raise ValueError("Proveedor no encontrado")

        if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
            raise ValueError("La fecha inicial no puede ser posterior a la fecha final")

        return PedidoRepository.obtener_por_proveedor_y_fechas(
            proveedor_id,
            fecha_inicio,
            fecha_fin
        )


    @staticmethod
    def obtener_todos():
        return PedidoRepository.obtener_todos()

    @staticmethod
    def obtener_por_id(pedido_id):
        pedido = PedidoRepository.obtener_por_id(pedido_id)

        if pedido is None:
            raise ValueError("Pedido no encontrado")

        return pedido

    @staticmethod
    def crear(datos):
        proveedor_id = datos.get("proveedor_id")
        detalles = datos.get("detalles")

        if not isinstance(proveedor_id, int) or isinstance(proveedor_id, bool):
            raise ValueError("El proveedor es obligatorio")

        proveedor = Proveedor.query.get(proveedor_id)

        if proveedor is None:
            raise ValueError("Proveedor no encontrado")

        if not proveedor.estado:
            raise ValueError("El proveedor está inactivo")

        if not isinstance(detalles, list) or not detalles:
            raise ValueError("El pedido debe incluir al menos un producto")

        productos_utilizados = set()
        total = Decimal("0.00")

        pedido = Pedido(
            proveedor_id=proveedor_id,
            estado="Pendiente",
            total=Decimal("0.00")
        )

        for item in detalles:
            producto_id = item.get("producto_id")
            cantidad = item.get("cantidad_solicitada")

            if not isinstance(producto_id, int) or isinstance(producto_id, bool):
                raise ValueError("El identificador del producto no es válido")

            if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
                raise ValueError("La cantidad solicitada debe ser un entero mayor que cero")

            if producto_id in productos_utilizados:
                raise ValueError("No se puede repetir un producto en el mismo pedido")

            productos_utilizados.add(producto_id)

            producto = Producto.query.get(producto_id)

            if producto is None:
                raise ValueError(f"Producto {producto_id} no encontrado")

            if not producto.estado:
                raise ValueError(f"El producto {producto.nombre} está inactivo")

            precio = Decimal(str(producto.precio_compra))

            if precio < 0:
                raise ValueError("El precio de compra no puede ser negativo")

            subtotal = precio * cantidad
            total += subtotal

            detalle = DetallePedido(
                producto_id=producto_id,
                cantidad_solicitada=cantidad,
                cantidad_recibida=0,
                precio_unitario=precio
            )

            pedido.detalles.append(detalle)

        pedido.total = total

        try:
            PedidoRepository.agregar(pedido)
            PedidoRepository.guardar()
            return pedido

        except Exception:
            PedidoRepository.revertir()
            raise
