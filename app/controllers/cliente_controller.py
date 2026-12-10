from flask import request
from flask_restx import Namespace, Resource, fields
from app.services.cliente_service import ClienteService

cliente_ns = Namespace('Clientes', description='RF-19 Registro y RF-20 historial de compras')
cliente_input = cliente_ns.model('RegistrarCliente', {
    'nombre': fields.String(required=True, max_length=150),
    'identificacion': fields.String(required=True, max_length=20),
    'telefono': fields.String(max_length=20),
    'correo': fields.String(max_length=120),
    'direccion': fields.String(max_length=255),
})
cliente_model = cliente_ns.inherit('ClienteRespuesta', cliente_input, {
    'id': fields.Integer, 'estado': fields.Boolean,
})
detalle_model = cliente_ns.model('CompraDetalle', {
    'producto_id': fields.Integer, 'cantidad': fields.Integer,
    'precio_unitario': fields.Float, 'descuento': fields.Float,
    'subtotal': fields.Float,
})
compra_model = cliente_ns.model('CompraCliente', {
    'id': fields.Integer, 'fecha': fields.DateTime, 'total': fields.Float,
    'detalles': fields.List(fields.Nested(detalle_model)),
})


@cliente_ns.route('/')
class Clientes(Resource):
    @cliente_ns.doc(security="Bearer")
    @cliente_ns.response(200, "Operacion exitosa")
    @cliente_ns.response(401, "Autenticacion requerida o invalida")
    @cliente_ns.response(403, "Permiso insuficiente")
    @cliente_ns.response(503, "Configuracion de autenticacion no disponible")
    @cliente_ns.marshal_list_with(cliente_model)
    def get(self):
        """RF-19 Consultar clientes registrados."""
        return ClienteService.obtener_todos()

    @cliente_ns.doc(security="Bearer")
    @cliente_ns.response(201, "Operacion exitosa")
    @cliente_ns.response(401, "Autenticacion requerida o invalida")
    @cliente_ns.response(403, "Permiso insuficiente")
    @cliente_ns.response(503, "Configuracion de autenticacion no disponible")
    @cliente_ns.expect(cliente_input, validate=True)
    @cliente_ns.marshal_with(cliente_model, code=201)
    @cliente_ns.response(400, 'Datos inválidos')
    @cliente_ns.response(409, 'Identificación duplicada')
    def post(self):
        """RF-19 Registrar cliente."""
        try:
            return ClienteService.crear(cliente_ns.payload), 201
        except ValueError as exc:
            cliente_ns.abort(400, str(exc))
        except FileExistsError as exc:
            cliente_ns.abort(409, str(exc))


@cliente_ns.route('/<int:cliente_id>')
class ClienteDetalle(Resource):
    @cliente_ns.doc(security="Bearer")
    @cliente_ns.response(200, "Operacion exitosa")
    @cliente_ns.response(401, "Autenticacion requerida o invalida")
    @cliente_ns.response(403, "Permiso insuficiente")
    @cliente_ns.response(503, "Configuracion de autenticacion no disponible")
    @cliente_ns.marshal_with(cliente_model)
    @cliente_ns.response(404, 'Cliente no encontrado')
    def get(self, cliente_id):
        """RF-19 Consultar por ID."""
        try:
            return ClienteService.obtener_por_id(cliente_id)
        except LookupError as exc:
            cliente_ns.abort(404, str(exc))


@cliente_ns.route('/<int:cliente_id>/historial')
class ClienteHistorial(Resource):
    @cliente_ns.doc(security="Bearer")
    @cliente_ns.response(200, "Operacion exitosa")
    @cliente_ns.response(401, "Autenticacion requerida o invalida")
    @cliente_ns.response(403, "Permiso insuficiente")
    @cliente_ns.response(503, "Configuracion de autenticacion no disponible")
    @cliente_ns.param('inicio', 'Fecha inicial UTC YYYY-MM-DD', required=True)
    @cliente_ns.param('fin', 'Fecha final UTC YYYY-MM-DD', required=True)
    @cliente_ns.marshal_list_with(compra_model)
    @cliente_ns.response(400, 'Intervalo inválido')
    @cliente_ns.response(404, 'Cliente no encontrado')
    def get(self, cliente_id):
        """RF-20 Compras confirmadas del cliente y sus detalles."""
        try:
            return ClienteService.historial(cliente_id, request.args.get('inicio'), request.args.get('fin'))
        except ValueError as exc:
            cliente_ns.abort(400, str(exc))
        except LookupError as exc:
            cliente_ns.abort(404, str(exc))
