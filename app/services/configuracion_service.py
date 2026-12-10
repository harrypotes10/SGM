from app import db
from app.models.configuracion import Configuracion
from app.repositories.configuracion_repository import ConfiguracionRepository


class ConfiguracionService:

    @staticmethod
    def obtener_configuracion():
        """Obtiene la configuración general del sistema."""
        return ConfiguracionRepository.obtener()

    @staticmethod
    def guardar_configuracion(datos):
        """Crea o actualiza la configuración general."""

        configuracion = ConfiguracionRepository.obtener()

        if configuracion is None:
            configuracion = Configuracion()

        configuracion.moneda = datos.get("moneda", "USD")
        configuracion.nombre_comercial = datos.get("nombre_comercial")
        configuracion.datos_comerciales = datos.get("datos_comerciales")

        try:
            db.session.add(configuracion)
            db.session.commit()
            return configuracion

        except Exception:
            db.session.rollback()
            raise