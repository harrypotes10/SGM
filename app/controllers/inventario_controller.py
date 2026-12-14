
from flask_restx import Namespace, Resource, fields
from app.authorization import datos_con_actor
from flask import request, send_file
from app.services.inventario_service import InventarioService
from app.services.etiqueta_service import EtiquetaService


inventario_ns = Namespace(
    "Inventario",
    description="Operaciones del modulo de inventario"
)


producto_model = inventario_ns.model("ProductoInventario", {
    "id": fields.Integer,
    "codigo": fields.String,
    "nombre": fields.String,
    "descripcion": fields.String,
    "categoria": fields.String,
    "precio_compra": fields.Float,
    "precio_venta": fields.Float,
    "stock_actual": fields.Integer,
    "stock_minimo": fields.Integer,
    "estado": fields.Boolean
})

producto_input = inventario_ns.model("RegistrarProducto", {
    "codigo": fields.String(required=True, max_length=50),
    "nombre": fields.String(required=True, max_length=150),
    "descripcion": fields.String(required=False),
    "categoria": fields.String(required=False, max_length=100),
    "precio_compra": fields.Float(required=True),
    "precio_venta": fields.Float(required=True),
    "stock_actual": fields.Integer(required=False),
    "stock_minimo": fields.Integer(required=False),
    "estado": fields.Boolean(required=False)
})

ajuste_model = inventario_ns.model("AjusteStock", {
    "cantidad": fields.Integer(required=True),
    "motivo": fields.String(required=True),
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token")
})


movimiento_model = inventario_ns.model("MovimientoStock", {
    "id": fields.Integer,
    "producto_id": fields.Integer,
    "tipo": fields.String,
    "cantidad": fields.Integer,
    "motivo": fields.String,
    "usuario_id": fields.Integer
})


recepcion_model = inventario_ns.model("Recepcion", {
    "id": fields.Integer,
    "pedido_id": fields.Integer,
    "usuario_id": fields.Integer
})


recepcion_input = inventario_ns.model("RegistrarRecepcion", {
    "detalle_pedido_id": fields.Integer(required=True),
    "cantidad": fields.Integer(required=True),
    "usuario_id": fields.Integer(required=False, description="Opcional: debe coincidir con el usuario del token"),
    "ubicacion": fields.String(required=False)
})


@inventario_ns.route("/productos")
class InventarioProductos(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.marshal_list_with(producto_model)
    def get(self):
        return InventarioService.obtener_productos()

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(201, "Producto registrado correctamente")
    @inventario_ns.response(400, "Datos del producto invalidos")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.expect(producto_input, validate=True)
    @inventario_ns.marshal_with(producto_model, code=201)
    def post(self):
        try:
            producto = InventarioService.crear_producto(inventario_ns.payload)
            return producto, 201
        except ValueError as e:
            inventario_ns.abort(400, str(e))


@inventario_ns.route("/productos/<int:producto_id>")
class InventarioProducto(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.marshal_with(producto_model)
    def get(self, producto_id):
        try:
            return InventarioService.obtener_producto_por_id(producto_id)
        except ValueError as e:
            inventario_ns.abort(404, str(e))


@inventario_ns.route("/alertas")
class InventarioAlertas(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.marshal_list_with(producto_model)
    def get(self):
        return InventarioService.obtener_alertas_stock()


@inventario_ns.route("/movimientos")
class InventarioMovimientos(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.marshal_list_with(movimiento_model)
    @inventario_ns.param("producto_id", "Filtrar por ID de producto")
    def get(self):
        producto_id = request.args.get("producto_id", type=int)

        try:
            return InventarioService.obtener_movimientos(producto_id)
        except ValueError as e:
            inventario_ns.abort(404, str(e))


@inventario_ns.route("/productos/<int:producto_id>/ajustes")
class InventarioAjustes(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(201, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.expect(ajuste_model, validate=True)
    @inventario_ns.marshal_with(producto_model, code=201)
    def post(self, producto_id):
        datos = datos_con_actor(inventario_ns.payload)

        try:
            return InventarioService.ajustar_stock(
                producto_id,
                datos["cantidad"],
                datos["motivo"],
                datos["usuario_id"]
            ), 201
        except ValueError as e:
            inventario_ns.abort(400, str(e))


@inventario_ns.route("/pedidos/<int:pedido_id>/recepciones")
class InventarioRecepciones(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(201, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.expect(recepcion_input, validate=True)
    @inventario_ns.marshal_with(recepcion_model, code=201)
    def post(self, pedido_id):
        datos = datos_con_actor(inventario_ns.payload)

        try:
            recepcion = InventarioService.recibir_mercaderia(
                pedido_id,
                datos["detalle_pedido_id"],
                datos["cantidad"],
                datos["usuario_id"],
                datos.get("ubicacion")
            )

            return recepcion, 201

        except ValueError as e:
            inventario_ns.abort(400, str(e))


categoria_input = inventario_ns.model("ClasificarProducto", {
    "categoria": fields.String(required=True, max_length=100)
})

stock_minimo_input = inventario_ns.model("ActualizarStockMinimo", {
    "stock_minimo": fields.Integer(required=True, min=0)
})

@inventario_ns.route("/productos/<int:producto_id>/categoria")
class InventarioCategoria(Resource):
    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Operacion exitosa")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.expect(categoria_input, validate=True)
    @inventario_ns.marshal_with(producto_model)
    def patch(self, producto_id):
        """Clasificación de catálogo para RF-22."""
        try:
            return InventarioService.clasificar(producto_id, inventario_ns.payload.get("categoria"))
        except LookupError as exc:
            inventario_ns.abort(404, str(exc))
        except ValueError as exc:
            inventario_ns.abort(400, str(exc))


@inventario_ns.route("/productos/<int:producto_id>/stock-minimo")
class InventarioStockMinimo(Resource):

    @inventario_ns.doc(security="Bearer")
    @inventario_ns.response(200, "Stock minimo actualizado")
    @inventario_ns.response(400, "Valor de stock minimo invalido")
    @inventario_ns.response(401, "Autenticacion requerida o invalida")
    @inventario_ns.response(403, "Permiso insuficiente")
    @inventario_ns.response(404, "Producto no encontrado")
    @inventario_ns.response(503, "Configuracion de autenticacion no disponible")
    @inventario_ns.expect(stock_minimo_input, validate=True)
    @inventario_ns.marshal_with(producto_model)
    def patch(self, producto_id):
        try:
            return InventarioService.actualizar_stock_minimo(
                producto_id,
                inventario_ns.payload.get("stock_minimo")
            )
        except LookupError as exc:
            inventario_ns.abort(404, str(exc))
        except ValueError as exc:
            inventario_ns.abort(400, str(exc))


class ArchivoPDF(fields.Raw):
    __schema_type__ = 'file'


@inventario_ns.route('/productos/<int:producto_id>/etiqueta.pdf')
class InventarioEtiqueta(Resource):
    @inventario_ns.doc(security='Bearer', produces=['application/pdf', 'application/json'])
    @inventario_ns.response(200, 'Etiqueta PDF generada', ArchivoPDF)
    @inventario_ns.response(401, 'Autenticacion requerida o invalida')
    @inventario_ns.response(403, 'Permiso insuficiente')
    @inventario_ns.response(404, 'Producto no encontrado')
    @inventario_ns.response(422, 'Producto inactivo o datos incompatibles con etiqueta')
    @inventario_ns.response(503, 'Configuracion de autenticacion no disponible')
    def get(self, producto_id):
        """RF-09: descargar etiqueta con nombre, precio vigente y codigo Code 128."""
        try:
            archivo = EtiquetaService.generar(producto_id)
        except LookupError as exc:
            return {'message': str(exc)}, 404
        except ValueError as exc:
            return {'message': str(exc)}, 422
        return send_file(archivo, mimetype='application/pdf', as_attachment=True,
                         download_name=f'etiqueta-producto-{producto_id}.pdf', max_age=0)
