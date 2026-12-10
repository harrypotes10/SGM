from flask import request
from flask_restx import Namespace, Resource, fields
from app.services.reporte_service import ReporteService

reporte_ns = Namespace('Reportes', description='RF-21 a RF-24 Consultas administrativas')
inventario = reporte_ns.model('ReporteInventario', {
    'id': fields.Integer, 'codigo': fields.String, 'nombre': fields.String,
    'categoria': fields.String, 'stock_actual': fields.Integer,
    'stock_minimo': fields.Integer, 'stock_bajo': fields.Boolean, 'estado': fields.Boolean,
})
producto = reporte_ns.model('ReporteVentaProducto', {
    'producto_id': fields.Integer, 'nombre': fields.String, 'categoria': fields.String,
    'unidades': fields.Integer, 'monto_neto': fields.Float,
})
categoria = reporte_ns.model('ReporteVentaCategoria', {
    'categoria': fields.String, 'unidades': fields.Integer, 'monto_neto': fields.Float,
})
ventas = reporte_ns.model('ReporteVentas', {
    'por_producto': fields.List(fields.Nested(producto)),
    'por_categoria': fields.List(fields.Nested(categoria)),
})
caja = reporte_ns.model('ReporteCajaCerrada', {
    'sesion_id': fields.Integer, 'estado': fields.String,
    **{k: fields.Float for k in ('saldo_inicial', 'ventas_efectivo', 'ingresos', 'egresos',
                                  'saldo_esperado', 'saldo_contado', 'diferencia')},
})
cliente = reporte_ns.model('ReporteClienteFrecuente', {
    'cliente_id': fields.Integer, 'identificacion': fields.String, 'nombre': fields.String,
    'compras': fields.Integer, 'monto_neto': fields.Float,
})


@reporte_ns.route('/inventario')
class Inventario(Resource):
    @reporte_ns.doc(security="Bearer")
    @reporte_ns.response(200, "Operacion exitosa")
    @reporte_ns.response(401, "Autenticacion requerida o invalida")
    @reporte_ns.response(403, "Permiso insuficiente")
    @reporte_ns.response(503, "Configuracion de autenticacion no disponible")
    @reporte_ns.marshal_list_with(inventario)
    def get(self):
        """RF-21 Existencias actuales y alerta de stock bajo."""
        return ReporteService.inventario()


@reporte_ns.route('/ventas')
class Ventas(Resource):
    @reporte_ns.doc(security="Bearer")
    @reporte_ns.response(200, "Operacion exitosa")
    @reporte_ns.response(401, "Autenticacion requerida o invalida")
    @reporte_ns.response(403, "Permiso insuficiente")
    @reporte_ns.response(503, "Configuracion de autenticacion no disponible")
    @reporte_ns.param('inicio', 'Fecha inicial UTC YYYY-MM-DD', required=True)
    @reporte_ns.param('fin', 'Fecha final UTC YYYY-MM-DD', required=True)
    @reporte_ns.marshal_with(ventas)
    @reporte_ns.response(400, 'Intervalo inválido')
    def get(self):
        """RF-22 Ventas confirmadas por producto y categoría actual."""
        try:
            return ReporteService.ventas(request.args.get('inicio'), request.args.get('fin'))
        except ValueError as exc:
            reporte_ns.abort(400, str(exc))


@reporte_ns.route('/caja/<int:sesion_id>')
class Caja(Resource):
    @reporte_ns.doc(security="Bearer")
    @reporte_ns.response(200, "Operacion exitosa")
    @reporte_ns.response(401, "Autenticacion requerida o invalida")
    @reporte_ns.response(403, "Permiso insuficiente")
    @reporte_ns.response(503, "Configuracion de autenticacion no disponible")
    @reporte_ns.marshal_with(caja)
    @reporte_ns.response(404, 'Sesión no encontrada')
    @reporte_ns.response(409, 'Sesión abierta')
    def get(self, sesion_id):
        """RF-23 Informe de una sesión cerrada."""
        try:
            return ReporteService.caja(sesion_id)
        except LookupError as exc:
            reporte_ns.abort(404, str(exc))
        except ValueError as exc:
            reporte_ns.abort(409, str(exc))


@reporte_ns.route('/clientes-frecuentes')
class ClientesFrecuentes(Resource):
    @reporte_ns.doc(security="Bearer")
    @reporte_ns.response(200, "Operacion exitosa")
    @reporte_ns.response(401, "Autenticacion requerida o invalida")
    @reporte_ns.response(403, "Permiso insuficiente")
    @reporte_ns.response(503, "Configuracion de autenticacion no disponible")
    @reporte_ns.param('inicio', 'Fecha inicial UTC YYYY-MM-DD', required=True)
    @reporte_ns.param('fin', 'Fecha final UTC YYYY-MM-DD', required=True)
    @reporte_ns.marshal_list_with(cliente)
    @reporte_ns.response(400, 'Intervalo inválido')
    def get(self):
        """RF-24 Clientes ordenados por número de compras confirmadas."""
        try:
            return ReporteService.clientes_frecuentes(request.args.get('inicio'), request.args.get('fin'))
        except ValueError as exc:
            reporte_ns.abort(400, str(exc))
