"""Interfaz local de facturacion: no se conecta a un proveedor fiscal."""
from uuid import uuid4


class FacturacionSimulada:
    def emitir(self, comprobante, resultado):
        if resultado == 'rechazada':
            return {'estado': 'Rechazada', 'numero_factura': None,
                    'identificador_externo': None}
        if resultado == 'autorizada':
            return {'estado': 'Autorizada',
                    'numero_factura': 'SIM-' + uuid4().hex[:20].upper(),
                    'identificador_externo': 'SIM-' + uuid4().hex}
        raise ValueError('Resultado de simulacion invalido.')
