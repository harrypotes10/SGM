
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime
from uuid import uuid4

from app import db
from app.models.venta import Venta
from app.models.detalle_venta import DetalleVenta
from app.models.pago import Pago
from app.models.ticket import Ticket
from app.models.movimiento_stock import MovimientoStock
from app.models.cliente import Cliente
from app.repositories.venta_repository import VentaRepository
from app.repositories.promocion_repository import PromocionRepository


class VentaService:

    @staticmethod
    def obtener_todas():
        return VentaRepository.obtener_todas()

    @staticmethod
    def obtener_por_id(venta_id):
        venta = VentaRepository.obtener_por_id(venta_id)

        if venta is None:
            raise ValueError("Venta no encontrada")

        return venta

    @staticmethod
    def crear(datos, usuario_id):

        if not isinstance(usuario_id, int) or isinstance(usuario_id, bool):
            raise ValueError("El usuario es obligatorio")

        sesion_caja_id = datos.get("sesion_caja_id")
        metodo_pago = datos.get("metodo_pago")
        importe_recibido_raw = datos.get("importe_recibido")
        detalles = datos.get("detalles")
        cliente_id = datos.get("cliente_id")

        if not isinstance(sesion_caja_id, int) or isinstance(sesion_caja_id, bool):
            raise ValueError("La sesión de caja es obligatoria")

        if metodo_pago not in ["Efectivo", "Tarjeta", "Transferencia"]:
            raise ValueError("Método de pago no válido")

        if not isinstance(detalles, list) or not detalles:
            raise ValueError("La venta debe contener al menos un producto")

        try:
            importe_recibido = Decimal(str(importe_recibido_raw))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError("El importe recibido debe ser numerico")

        if not importe_recibido.is_finite() or importe_recibido < 0:
            raise ValueError("El importe recibido debe ser un valor no negativo")

        sesion = VentaRepository.obtener_sesion_caja(sesion_caja_id)

        if sesion is None or sesion.estado != "Abierta":
            raise ValueError("La sesión de caja no existe o está cerrada")

        if cliente_id is not None:
            if not isinstance(cliente_id, int) or isinstance(cliente_id, bool):
                raise ValueError("El cliente no es válido")

            cliente = Cliente.query.get(cliente_id)

            if cliente is None or not cliente.estado:
                raise ValueError("Cliente no encontrado o inactivo")

        productos_procesados = set()
        lineas = []
        subtotal_general = Decimal("0.00")
        descuento_general = Decimal("0.00")

        fecha_actual = datetime.utcnow()
        promociones = PromocionRepository.obtener_vigentes(fecha_actual)

        try:
            for item in detalles:

                producto_id = item.get("producto_id")
                cantidad = item.get("cantidad")

                if not isinstance(producto_id, int) or isinstance(producto_id, bool):
                    raise ValueError("Identificador de producto no válido")

                if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
                    raise ValueError("La cantidad debe ser un entero positivo")

                if producto_id in productos_procesados:
                    raise ValueError("No se permite repetir un producto en la misma venta")

                productos_procesados.add(producto_id)

                producto = VentaRepository.obtener_producto(producto_id)

                if producto is None or not producto.estado:
                    raise ValueError(f"Producto {producto_id} no encontrado o inactivo")

                if producto.stock_actual < cantidad:
                    raise ValueError(
                        f"Stock insuficiente para el producto {producto.nombre}"
                    )

                precio = Decimal(str(producto.precio_venta))

                promociones_producto = [
                    p for p in promociones
                    if p.producto_id == producto.id
                ]

                porcentaje = max(
                    (Decimal(str(p.porcentaje_descuento))
                     for p in promociones_producto),
                    default=Decimal("0")
                )

                importe_bruto = (precio * cantidad).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                descuento = (
                    importe_bruto * porcentaje / Decimal("100")
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                importe_neto = importe_bruto - descuento

                subtotal_general += importe_bruto
                descuento_general += descuento

                lineas.append({
                    "producto": producto,
                    "cantidad": cantidad,
                    "precio": precio,
                    "porcentaje": porcentaje,
                    "subtotal": importe_neto
                })

            total = subtotal_general - descuento_general

            if importe_recibido != total:
                raise ValueError("El importe recibido debe coincidir exactamente con el total de la venta")

            venta = Venta(
                cliente_id=cliente_id,
                sesion_caja_id=sesion_caja_id,
                usuario_id=usuario_id,
                subtotal=subtotal_general,
                descuento=descuento_general,
                total=total,
                estado="Confirmada"
            )

            VentaRepository.agregar(venta)
            db.session.flush()

            for linea in lineas:

                producto = linea["producto"]
                cantidad = linea["cantidad"]

                detalle = DetalleVenta(
                    venta_id=venta.id,
                    producto_id=producto.id,
                    nombre_producto=producto.nombre,
                    codigo_producto=producto.codigo,
                    cantidad=cantidad,
                    precio_unitario=linea["precio"],
                    descuento=linea["porcentaje"],
                    subtotal=linea["subtotal"]
                )

                producto.stock_actual -= cantidad

                movimiento = MovimientoStock(
                    producto_id=producto.id,
                    tipo="Venta",
                    cantidad=-cantidad,
                    motivo=f"Venta #{venta.id}",
                    usuario_id=usuario_id
                )

                VentaRepository.agregar(detalle)
                VentaRepository.agregar(movimiento)

            pago = Pago(
                venta_id=venta.id,
                metodo_pago=metodo_pago,
                importe=total
            )

            ticket = Ticket(
                venta_id=venta.id,
                numero=f"TKT-{uuid4().hex[:12].upper()}"
            )

            VentaRepository.agregar(pago)
            VentaRepository.agregar(ticket)

            db.session.commit()

            return venta

        except Exception:
            db.session.rollback()
            raise
