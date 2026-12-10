
from datetime import datetime
from flask_restx import Namespace, Resource, fields

from app.services.promocion_service import PromocionService


promocion_ns = Namespace(
    "Promociones",
    description="Operaciones del modulo de promociones"
)


promocion_input = promocion_ns.model("RegistrarPromocion", {
    "nombre": fields.String(required=True),
    "descripcion": fields.String,
    "producto_id": fields.Integer(required=True),
    "porcentaje_descuento": fields.Float(required=True),
    "fecha_inicio": fields.DateTime(required=True),
    "fecha_fin": fields.DateTime(required=True)
})


promocion_model = promocion_ns.model("Promocion", {
    "id": fields.Integer,
    "nombre": fields.String,
    "descripcion": fields.String,
    "producto_id": fields.Integer,
    "porcentaje_descuento": fields.Float,
    "fecha_inicio": fields.DateTime,
    "fecha_fin": fields.DateTime,
    "estado": fields.Boolean
})


estado_input = promocion_ns.model("EstadoPromocion", {
    "estado": fields.Boolean(required=True)
})


@promocion_ns.route("/")
class PromocionesLista(Resource):

    @promocion_ns.doc(security="Bearer")
    @promocion_ns.response(200, "Operacion exitosa")
    @promocion_ns.response(401, "Autenticacion requerida o invalida")
    @promocion_ns.response(403, "Permiso insuficiente")
    @promocion_ns.response(503, "Configuracion de autenticacion no disponible")
    @promocion_ns.marshal_list_with(promocion_model)
    def get(self):
        return PromocionService.obtener_todas()

    @promocion_ns.doc(security="Bearer")
    @promocion_ns.response(201, "Operacion exitosa")
    @promocion_ns.response(401, "Autenticacion requerida o invalida")
    @promocion_ns.response(403, "Permiso insuficiente")
    @promocion_ns.response(503, "Configuracion de autenticacion no disponible")
    @promocion_ns.expect(promocion_input, validate=True)
    @promocion_ns.marshal_with(promocion_model, code=201)
    def post(self):
        datos = promocion_ns.payload

        try:
            promocion = PromocionService.crear(datos)
            return promocion, 201

        except ValueError as e:
            promocion_ns.abort(400, str(e))


@promocion_ns.route("/<int:promocion_id>")
class PromocionDetalle(Resource):

    @promocion_ns.doc(security="Bearer")
    @promocion_ns.response(200, "Operacion exitosa")
    @promocion_ns.response(401, "Autenticacion requerida o invalida")
    @promocion_ns.response(403, "Permiso insuficiente")
    @promocion_ns.response(503, "Configuracion de autenticacion no disponible")
    @promocion_ns.marshal_with(promocion_model)
    def get(self, promocion_id):
        try:
            return PromocionService.obtener_por_id(promocion_id)

        except ValueError as e:
            promocion_ns.abort(404, str(e))


@promocion_ns.route("/<int:promocion_id>/estado")
class PromocionEstado(Resource):

    @promocion_ns.doc(security="Bearer")
    @promocion_ns.response(200, "Operacion exitosa")
    @promocion_ns.response(401, "Autenticacion requerida o invalida")
    @promocion_ns.response(403, "Permiso insuficiente")
    @promocion_ns.response(503, "Configuracion de autenticacion no disponible")
    @promocion_ns.expect(estado_input, validate=True)
    @promocion_ns.marshal_with(promocion_model)
    def patch(self, promocion_id):
        datos = promocion_ns.payload

        try:
            return PromocionService.cambiar_estado(
                promocion_id,
                datos["estado"]
            )

        except ValueError as e:
            promocion_ns.abort(400, str(e))
