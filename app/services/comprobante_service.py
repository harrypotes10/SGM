"""Consulta de ticket y solicitud de factura despues de confirmar la venta."""
from flask import current_app
from app import db
from app.models.factura import Factura
from app.repositories.venta_repository import VentaRepository
from app.services.facturacion_adapter import FacturacionSimulada


class ErrorComprobante(Exception):
    def __init__(self, mensaje, codigo):
        super().__init__(mensaje)
        self.codigo = codigo


def _fecha(fecha):
    # Los modelos existentes guardan fechas UTC sin zona.
    return fecha.isoformat() + 'Z'


def _ticket(venta):
    if venta.estado != 'Confirmada' or venta.ticket is None or venta.pago is None:
        raise ErrorComprobante('La venta no tiene un ticket confirmado.', 409)
    return {
        'venta_id': venta.id, 'numero': venta.ticket.numero,
        'fecha_emision': _fecha(venta.ticket.fecha_emision),
        'cliente_id': venta.cliente_id, 'moneda': 'USD',
        'detalles': [dict(producto_id=d.producto_id,
                          nombre=d.nombre_producto if d.nombre_producto is not None else d.producto.nombre,
                          codigo=d.codigo_producto if d.codigo_producto is not None else d.producto.codigo,
                          datos_catalogo_historicos=d.nombre_producto is not None and d.codigo_producto is not None,
                          cantidad=d.cantidad, precio_unitario=float(d.precio_unitario),
                          descuento_porcentaje=float(d.descuento), subtotal=float(d.subtotal))
                     for d in sorted(venta.detalles, key=lambda x: x.id)],
        'subtotal': float(venta.subtotal), 'descuento': float(venta.descuento),
        'total': float(venta.total), 'metodo_pago': venta.pago.metodo_pago,
        'importe_pago': float(venta.pago.importe)
    }


def _factura(factura):
    return dict(id=factura.id, venta_id=factura.venta_id,
                estado=factura.estado, numero_factura=factura.numero_factura,
                identificador_externo=factura.identificador_externo,
                fecha_emision=_fecha(factura.fecha_emision), simulada=True)


class ComprobanteService:
    @staticmethod
    def ticket(venta_id):
        venta = VentaRepository.obtener_por_id(venta_id)
        if venta is None:
            raise ErrorComprobante('Venta no encontrada.', 404)
        return _ticket(venta)

    @staticmethod
    def factura(venta_id):
        if VentaRepository.obtener_por_id(venta_id) is None:
            raise ErrorComprobante('Venta no encontrada.', 404)
        factura = VentaRepository.obtener_factura(venta_id)
        if factura is None:
            raise ErrorComprobante('Factura no solicitada.', 404)
        return _factura(factura)

    @staticmethod
    def solicitar_factura(venta_id, resultado):
        if resultado not in ('autorizada', 'rechazada'):
            raise ErrorComprobante('Resultado de simulacion invalido.', 400)
        if current_app.config.get('FACTURACION_MODO') != 'simulada':
            raise ErrorComprobante('Adaptador de facturacion no disponible.', 503)
        try:
            # Serializa solicitudes de la misma venta en PostgreSQL.
            venta = VentaRepository.bloquear_venta(venta_id)
            if venta is None:
                raise ErrorComprobante('Venta no encontrada.', 404)
            datos = _ticket(venta)
            factura = VentaRepository.obtener_factura(venta_id)
            if factura is not None and factura.estado == 'Autorizada':
                if resultado != 'autorizada':
                    raise ErrorComprobante('Una factura autorizada no puede rechazarse.', 409)
                respuesta = _factura(factura)
                db.session.commit()
                return respuesta
            if factura is None:
                factura = Factura(venta_id=venta_id)
                VentaRepository.agregar(factura)
            salida = FacturacionSimulada().emitir(datos, resultado)
            factura.estado = salida['estado']
            factura.numero_factura = salida['numero_factura']
            factura.identificador_externo = salida['identificador_externo']
            db.session.flush()
            respuesta = _factura(factura)
            db.session.commit()
            return respuesta
        except Exception:
            db.session.rollback()
            raise
