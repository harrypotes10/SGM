
from flask import request
from flask_restx import Namespace, Resource, fields

from app.services.configuracion_service import ConfiguracionService


configuracion_ns = Namespace(
    "configuracion",
    description="Operaciones de configuración del sistema"
)


configuracion_model = configuracion_ns.model(
    "Configuracion",
    {
        "moneda": fields.String(
            required=True,
            description="Moneda utilizada por el sistema",
            example="USD"
        ),
        "nombre_comercial": fields.String(
            required=True,
            description="Nombre comercial del minimercado",
            example="Minimercado Central"
        ),
        "datos_comerciales": fields.String(
            required=False,
            description="Información comercial adicional",
            example="Dirección y teléfono del negocio"
        )
    }
)


@configuracion_ns.route("/")
class ConfiguracionResource(Resource):

    @configuracion_ns.doc(security="Bearer")
    @configuracion_ns.response(200, "Operacion exitosa")
    @configuracion_ns.response(401, "Autenticacion requerida o invalida")
    @configuracion_ns.response(403, "Permiso insuficiente")
    @configuracion_ns.response(503, "Configuracion de autenticacion no disponible")
    @configuracion_ns.doc(
        description="Obtiene la configuración general del sistema"
    )
    def get(self):
        configuracion = ConfiguracionService.obtener_configuracion()

        if configuracion is None:
            return {
                "mensaje": "No existe una configuración registrada"
            }, 404

        return {
            "id": configuracion.id,
            "moneda": configuracion.moneda,
            "nombre_comercial": configuracion.nombre_comercial,
            "datos_comerciales": configuracion.datos_comerciales
        }, 200

    @configuracion_ns.doc(security="Bearer")
    @configuracion_ns.response(200, "Operacion exitosa")
    @configuracion_ns.response(401, "Autenticacion requerida o invalida")
    @configuracion_ns.response(403, "Permiso insuficiente")
    @configuracion_ns.response(503, "Configuracion de autenticacion no disponible")
    @configuracion_ns.expect(configuracion_model, validate=True)
    @configuracion_ns.doc(
        description="Crea o actualiza la configuración general"
    )
    def post(self):
        datos = request.get_json()

        try:
            configuracion = ConfiguracionService.guardar_configuracion(datos)

            return {
                "mensaje": "Configuración guardada correctamente",
                "configuracion": {
                    "id": configuracion.id,
                    "moneda": configuracion.moneda,
                    "nombre_comercial": configuracion.nombre_comercial,
                    "datos_comerciales": configuracion.datos_comerciales
                }
            }, 200

        except Exception:
            return {
                "mensaje": "Error al guardar la configuración"
            }, 500
