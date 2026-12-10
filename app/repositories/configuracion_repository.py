
from app import db
from app.models.configuracion import Configuracion


class ConfiguracionRepository:

    @staticmethod
    def obtener():
        """Obtiene la configuración registrada."""
        return Configuracion.query.order_by(
            Configuracion.id.asc()
        ).first()

    @staticmethod
    def obtener_por_id(configuracion_id):
        """Busca una configuración por su identificador."""
        return db.session.get(Configuracion, configuracion_id)

    @staticmethod
    def guardar(configuracion):
        """Guarda una configuración en la base de datos."""
        try:
            db.session.add(configuracion)
            db.session.commit()
            return configuracion

        except Exception:
            db.session.rollback()
            raise
