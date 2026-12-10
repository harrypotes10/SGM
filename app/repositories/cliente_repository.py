from app import db
from app.models.cliente import Cliente
from app.models.venta import Venta
from sqlalchemy.orm import selectinload


class ClienteRepository:
    @staticmethod
    def obtener_todos():
        return Cliente.query.order_by(Cliente.id).all()

    @staticmethod
    def obtener_por_id(cliente_id):
        return db.session.get(Cliente, cliente_id)

    @staticmethod
    def obtener_por_identificacion(identificacion):
        return Cliente.query.filter_by(identificacion=identificacion).first()

    @staticmethod
    def guardar(cliente):
        try:
            db.session.add(cliente)
            db.session.commit()
            return cliente
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def historial(cliente_id, inicio, fin):
        return (Venta.query.options(selectinload(Venta.detalles))
                .filter(Venta.cliente_id == cliente_id,
                        Venta.estado == 'Confirmada', Venta.fecha >= inicio,
                        Venta.fecha < fin).order_by(Venta.fecha, Venta.id).all())
