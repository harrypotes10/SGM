
from flask import request
from flask_restx import Namespace, Resource, fields

from app.services.proveedor_service import ProveedorService


proveedor_ns = Namespace(
    "proveedores",
    description="Operaciones de gestion de proveedores"
)


proveedor_model = proveedor_ns.model(
    "Proveedor",
    {
        "nombre": fields.String(required=True, description="Nombre del proveedor"),
        "ruc": fields.String(required=True, description="RUC de 13 digitos"),
        "telefono": fields.String(description="Telefono del proveedor"),
        "correo": fields.String(description="Correo electronico"),
        "direccion": fields.String(description="Direccion del proveedor"),
        "estado": fields.Boolean(description="Estado del proveedor")
    }
)


proveedor_actualizar_model = proveedor_ns.model(
    "ActualizarProveedor",
    {
        "nombre": fields.String(),
        "ruc": fields.String(),
        "telefono": fields.String(),
        "correo": fields.String(),
        "direccion": fields.String(),
        "estado": fields.Boolean()
    }
)


estado_model = proveedor_ns.model(
    "EstadoProveedor",
    {
        "estado": fields.Boolean(required=True)
    }
)


def convertir_proveedor(proveedor):
    return {
        "id": proveedor.id,
        "nombre": proveedor.nombre,
        "ruc": proveedor.ruc,
        "telefono": proveedor.telefono,
        "correo": proveedor.correo,
        "direccion": proveedor.direccion,
        "estado": proveedor.estado
    }


@proveedor_ns.route("/")
class ProveedorListaResource(Resource):

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(200, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.doc(description="Lista todos los proveedores")
    def get(self):
        proveedores = ProveedorService.obtener_todos()

        return [
            convertir_proveedor(proveedor)
            for proveedor in proveedores
        ], 200

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(201, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.expect(proveedor_model, validate=True)
    @proveedor_ns.doc(description="Registra un nuevo proveedor")
    def post(self):
        try:
            proveedor = ProveedorService.crear(request.get_json())

            return {
                "mensaje": "Proveedor registrado correctamente",
                "proveedor": convertir_proveedor(proveedor)
            }, 201

        except ValueError as error:
            return {"mensaje": str(error)}, 400

        except Exception:
            return {"mensaje": "Error al registrar el proveedor"}, 500


@proveedor_ns.route("/<int:proveedor_id>")
class ProveedorResource(Resource):

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(200, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.doc(description="Consulta un proveedor por su ID")
    def get(self, proveedor_id):
        try:
            proveedor = ProveedorService.obtener_por_id(proveedor_id)
            return convertir_proveedor(proveedor), 200

        except ValueError as error:
            return {"mensaje": str(error)}, 404

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(200, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.expect(proveedor_actualizar_model, validate=True)
    @proveedor_ns.doc(description="Actualiza los datos de un proveedor")
    def put(self, proveedor_id):
        try:
            proveedor = ProveedorService.actualizar(
                proveedor_id,
                request.get_json()
            )

            return {
                "mensaje": "Proveedor actualizado correctamente",
                "proveedor": convertir_proveedor(proveedor)
            }, 200

        except ValueError as error:
            return {"mensaje": str(error)}, 400

        except Exception:
            return {"mensaje": "Error al actualizar el proveedor"}, 500

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(200, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.expect(estado_model, validate=True)
    @proveedor_ns.doc(description="Cambia el estado de un proveedor")
    def patch(self, proveedor_id):
        try:
            datos = request.get_json()

            proveedor = ProveedorService.cambiar_estado(
                proveedor_id,
                datos["estado"]
            )

            return {
                "mensaje": "Estado actualizado correctamente",
                "proveedor": convertir_proveedor(proveedor)
            }, 200

        except ValueError as error:
            return {"mensaje": str(error)}, 400

        except Exception:
            return {"mensaje": "Error al cambiar el estado"}, 500

    @proveedor_ns.doc(security="Bearer")
    @proveedor_ns.response(200, "Operacion exitosa")
    @proveedor_ns.response(401, "Autenticacion requerida o invalida")
    @proveedor_ns.response(403, "Permiso insuficiente")
    @proveedor_ns.response(503, "Configuracion de autenticacion no disponible")
    @proveedor_ns.doc(description="Elimina un proveedor")
    def delete(self, proveedor_id):
        try:
            ProveedorService.eliminar(proveedor_id)

            return {
                "mensaje": "Proveedor eliminado correctamente"
            }, 200

        except ValueError as error:
            return {"mensaje": str(error)}, 404

        except Exception:
            return {"mensaje": "Error al eliminar el proveedor"}, 500
