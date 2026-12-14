
from flask import request
from flask_restx import Namespace, Resource, fields

from app.services.pedido_service import PedidoService


pedido_ns = Namespace(
    "Pedidos",
    description="Operaciones de gestion de pedidos"
)


detalle_pedido_model = pedido_ns.model("DetallePedido", {
    "producto_id": fields.Integer(required=True),
    "cantidad_solicitada": fields.Integer(required=True)
})


pedido_input = pedido_ns.model("CrearPedido", {
    "proveedor_id": fields.Integer(required=True),
    "detalles": fields.List(
        fields.Nested(detalle_pedido_model),
        required=True
    )
})


detalle_pedido_output = pedido_ns.model("DetallePedidoRespuesta", {
    "id": fields.Integer,
    "producto_id": fields.Integer,
    "cantidad_solicitada": fields.Integer,
    "cantidad_recibida": fields.Integer,
    "precio_unitario": fields.Float
})


pedido_output = pedido_ns.model("PedidoRespuesta", {
    "id": fields.Integer,
    "proveedor_id": fields.Integer,
    "fecha": fields.DateTime,
    "estado": fields.String,
    "total": fields.Float,
    "detalles": fields.List(fields.Nested(detalle_pedido_output))
})


def convertir_pedido(pedido):
    return {
        "id": pedido.id,
        "proveedor_id": pedido.proveedor_id,
        "fecha": pedido.fecha.isoformat() if pedido.fecha else None,
        "estado": pedido.estado,
        "total": float(pedido.total),
        "detalles": [
            {
                "id": detalle.id,
                "producto_id": detalle.producto_id,
                "cantidad_solicitada": detalle.cantidad_solicitada,
                "cantidad_recibida": detalle.cantidad_recibida,
                "precio_unitario": float(detalle.precio_unitario)
            }
            for detalle in pedido.detalles
        ]
    }


@pedido_ns.route("/")
class PedidoListaResource(Resource):

    @pedido_ns.doc(security="Bearer")
    @pedido_ns.response(200, "Operacion exitosa")
    @pedido_ns.response(401, "Autenticacion requerida o invalida")
    @pedido_ns.response(403, "Permiso insuficiente")
    @pedido_ns.response(503, "Configuracion de autenticacion no disponible")
    @pedido_ns.doc(description="Consulta todos los pedidos")
    def get(self):
        pedidos = PedidoService.obtener_todos()

        return [
            convertir_pedido(pedido)
            for pedido in pedidos
        ], 200

    @pedido_ns.doc(security="Bearer")
    @pedido_ns.expect(pedido_input, validate=True)
    @pedido_ns.response(201, "Pedido registrado correctamente")
    @pedido_ns.response(400, "Datos incorrectos")
    @pedido_ns.response(401, "Autenticacion requerida o invalida")
    @pedido_ns.response(403, "Permiso insuficiente")
    @pedido_ns.response(503, "Configuracion de autenticacion no disponible")
    @pedido_ns.doc(description="Registra un pedido con sus productos")
    def post(self):
        try:
            pedido = PedidoService.crear(request.get_json())

            return {
                "mensaje": "Pedido registrado correctamente",
                "pedido": convertir_pedido(pedido)
            }, 201

        except ValueError as error:
            return {"mensaje": str(error)}, 400

        except Exception:
            return {"mensaje": "Error al registrar el pedido"}, 500


@pedido_ns.route("/<int:pedido_id>")
class PedidoResource(Resource):

    @pedido_ns.doc(security="Bearer")
    @pedido_ns.response(200, "Operacion exitosa")
    @pedido_ns.response(401, "Autenticacion requerida o invalida")
    @pedido_ns.response(403, "Permiso insuficiente")
    @pedido_ns.response(404, "Pedido no encontrado")
    @pedido_ns.response(503, "Configuracion de autenticacion no disponible")
    def get(self, pedido_id):
        try:
            pedido = PedidoService.obtener_por_id(pedido_id)
            return convertir_pedido(pedido), 200

        except ValueError as error:
            return {"mensaje": str(error)}, 404


@pedido_ns.route("/proveedor/<int:proveedor_id>")
class PedidoProveedorResource(Resource):

    @pedido_ns.doc(security="Bearer")
    @pedido_ns.param("fecha_inicio", "Fecha inicial: YYYY-MM-DD")
    @pedido_ns.param("fecha_fin", "Fecha final: YYYY-MM-DD")
    @pedido_ns.response(200, "Operacion exitosa")
    @pedido_ns.response(400, "Fechas incorrectas")
    @pedido_ns.response(404, "Proveedor no encontrado")
    @pedido_ns.response(401, "Autenticacion requerida o invalida")
    @pedido_ns.response(403, "Permiso insuficiente")
    @pedido_ns.response(503, "Configuracion de autenticacion no disponible")
    @pedido_ns.doc(description="Consulta el historial de pedidos de un proveedor")
    def get(self, proveedor_id):
        from datetime import datetime, time

        try:
            inicio = request.args.get("fecha_inicio")
            fin = request.args.get("fecha_fin")

            fecha_inicio = (
                datetime.combine(
                    datetime.strptime(inicio, "%Y-%m-%d").date(),
                    time.min
                ) if inicio else None
            )

            fecha_fin = (
                datetime.combine(
                    datetime.strptime(fin, "%Y-%m-%d").date(),
                    time.max
                ) if fin else None
            )

            pedidos = PedidoService.obtener_por_proveedor_y_fechas(
                proveedor_id,
                fecha_inicio,
                fecha_fin
            )

            return [
                convertir_pedido(pedido)
                for pedido in pedidos
            ], 200

        except ValueError as error:
            return {"mensaje": str(error)}, 400
