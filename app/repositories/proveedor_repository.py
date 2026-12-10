
from app import db
from app.models.proveedor import Proveedor


class ProveedorRepository:

    @staticmethod
    def obtener_todos():
        """Obtiene todos los proveedores."""
        return Proveedor.query.order_by(
            Proveedor.id.asc()
        ).all()

    @staticmethod
    def obtener_por_id(proveedor_id):
        """Busca un proveedor por su identificador."""
        return db.session.get(Proveedor, proveedor_id)

    @staticmethod
    def obtener_por_ruc(ruc):
        """Busca un proveedor por su RUC."""
        return Proveedor.query.filter_by(ruc=ruc).first()

    @staticmethod
    def guardar(proveedor):
        """Guarda un proveedor en la base de datos."""
        try:
            db.session.add(proveedor)
            db.session.commit()
            return proveedor

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def eliminar(proveedor):
        """Elimina un proveedor de la base de datos."""
        try:
            db.session.delete(proveedor)
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise
