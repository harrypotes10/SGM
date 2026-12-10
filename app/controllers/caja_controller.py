
from flask_restx import Namespace, Resource, fields
from app.authorization import datos_con_actor
from app.services.caja_service import CajaService


caja_ns = Namespace(
    "Caja",
    description="Operaciones de apertura, movimientos y cierre de caja"
)


sesion_model = caja_ns.model("SesionCaja", {
    "id": fields.Integer,
    "usuario_apertura_id": fields.Integer,
    "usuario_cierre_id": fields.Integer,
    "fecha_apertura": fields.DateTime,
    "fecha_cierre": fields.DateTime,
    "saldo_inicial": fields.Float,
    "saldo_esperado": fields.Float,
    "saldo_contado": fields.Float,
    "diferencia": fields.Float,
    "estado": fields.String
})


apertura_input = caja_ns.model("AbrirCaja", {
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token"),
    "saldo_inicial": fields.Float(required=True)
})


movimiento_model = caja_ns.model("MovimientoCaja", {
    "id": fields.Integer,
    "sesion_caja_id": fields.Integer,
    "usuario_id": fields.Integer,
    "tipo": fields.String,
    "concepto": fields.String,
    "importe": fields.Float,
    "fecha": fields.DateTime
})


movimiento_input = caja_ns.model("RegistrarMovimientoCaja", {
    "sesion_caja_id": fields.Integer(required=True),
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token"),
    "tipo": fields.String(
        required=True,
        enum=["Ingreso", "Egreso"]
    ),
    "concepto": fields.String(required=True),
    "importe": fields.Float(required=True)
})


cierre_input = caja_ns.model("CerrarCaja", {
    "sesion_caja_id": fields.Integer(required=True),
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token"),
    "saldo_contado": fields.Float(required=True)
})


@caja_ns.route("/sesiones")
class CajaSesiones(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(200, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.marshal_list_with(sesion_model)
    def get(self):
        return CajaService.obtener_sesiones()


@caja_ns.route("/sesiones/<int:sesion_id>")
class CajaSesion(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(200, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.marshal_with(sesion_model)
    def get(self, sesion_id):
        try:
            return CajaService.obtener_por_id(sesion_id)
        except ValueError as e:
            caja_ns.abort(404, str(e))


@caja_ns.route("/abrir")
class CajaAbrir(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(201, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.expect(apertura_input, validate=True)
    @caja_ns.marshal_with(sesion_model, code=201)
    def post(self):
        try:
            sesion = CajaService.abrir(datos_con_actor(caja_ns.payload))
            return sesion, 201
        except ValueError as e:
            caja_ns.abort(400, str(e))


@caja_ns.route("/movimientos")
class CajaMovimientos(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(201, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.expect(movimiento_input, validate=True)
    @caja_ns.marshal_with(movimiento_model, code=201)
    def post(self):
        try:
            movimiento = CajaService.registrar_movimiento(
                datos_con_actor(caja_ns.payload)
            )
            return movimiento, 201
        except ValueError as e:
            caja_ns.abort(400, str(e))


@caja_ns.route("/sesiones/<int:sesion_id>/movimientos")
class CajaConsultarMovimientos(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(200, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.marshal_list_with(movimiento_model)
    def get(self, sesion_id):
        try:
            return CajaService.obtener_movimientos(sesion_id)
        except ValueError as e:
            caja_ns.abort(404, str(e))


@caja_ns.route("/cerrar")
class CajaCerrar(Resource):

    @caja_ns.doc(security="Bearer")
    @caja_ns.response(200, "Operacion exitosa")
    @caja_ns.response(401, "Autenticacion requerida o invalida")
    @caja_ns.response(403, "Permiso insuficiente")
    @caja_ns.response(503, "Configuracion de autenticacion no disponible")
    @caja_ns.expect(cierre_input, validate=True)
    @caja_ns.marshal_with(sesion_model)
    def post(self):
        try:
            return CajaService.cerrar(datos_con_actor(caja_ns.payload))
        except ValueError as e:
            caja_ns.abort(400, str(e))
