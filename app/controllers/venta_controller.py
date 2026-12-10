
from flask_restx import Namespace, Resource, fields
from app.authorization import datos_con_actor

from app.services.venta_service import VentaService


venta_ns = Namespace(
    "Ventas",
    description="Operaciones del modulo de ventas"
)


detalle_venta_model = venta_ns.model("DetalleVenta", {
    "producto_id": fields.Integer(required=True),
    "cantidad": fields.Integer(required=True)
})


venta_input = venta_ns.model("RegistrarVenta", {
    "sesion_caja_id": fields.Integer(required=True),
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token"),
    "cliente_id": fields.Integer(required=False),
    "metodo_pago": fields.String(
        required=True,
        enum=["Efectivo", "Tarjeta", "Transferencia"]
    ),
    "detalles": fields.List(
        fields.Nested(detalle_venta_model),
        required=True
    )
})


venta_model = venta_ns.model("Venta", {
    "id": fields.Integer,
    "cliente_id": fields.Integer,
    "sesion_caja_id": fields.Integer,
    "usuario_id": fields.Integer,
    "fecha": fields.DateTime,
    "subtotal": fields.Float,
    "descuento": fields.Float,
    "total": fields.Float,
    "estado": fields.String
})


@venta_ns.route("/")
class VentasLista(Resource):

    @venta_ns.doc(security="Bearer")
    @venta_ns.response(200, "Operacion exitosa")
    @venta_ns.response(401, "Autenticacion requerida o invalida")
    @venta_ns.response(403, "Permiso insuficiente")
    @venta_ns.response(503, "Configuracion de autenticacion no disponible")
    @venta_ns.marshal_list_with(venta_model)
    def get(self):
        return VentaService.obtener_todas()

    @venta_ns.doc(security="Bearer")
    @venta_ns.response(201, "Operacion exitosa")
    @venta_ns.response(401, "Autenticacion requerida o invalida")
    @venta_ns.response(403, "Permiso insuficiente")
    @venta_ns.response(503, "Configuracion de autenticacion no disponible")
    @venta_ns.expect(venta_input, validate=True)
    @venta_ns.marshal_with(venta_model, code=201)
    def post(self):
        datos = datos_con_actor(venta_ns.payload)

        try:
            venta = VentaService.crear(
                datos,
                datos["usuario_id"]
            )

            return venta, 201

        except ValueError as e:
            venta_ns.abort(400, str(e))


@venta_ns.route("/<int:venta_id>")
class VentaDetalle(Resource):

    @venta_ns.doc(security="Bearer")
    @venta_ns.response(200, "Operacion exitosa")
    @venta_ns.response(401, "Autenticacion requerida o invalida")
    @venta_ns.response(403, "Permiso insuficiente")
    @venta_ns.response(503, "Configuracion de autenticacion no disponible")
    @venta_ns.marshal_with(venta_model)
    def get(self, venta_id):
        try:
            return VentaService.obtener_por_id(venta_id)

        except ValueError as e:
            venta_ns.abort(404, str(e))
