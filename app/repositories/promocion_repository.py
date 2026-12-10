
from app.models.promocion import Promocion


class PromocionRepository:

    @staticmethod
    def obtener_todas():
        return Promocion.query.order_by(
            Promocion.id.desc()
        ).all()

    @staticmethod
    def obtener_por_id(promocion_id):
        return Promocion.query.get(promocion_id)

    @staticmethod
    def obtener_por_producto(producto_id):
        return Promocion.query.filter_by(
            producto_id=producto_id
        ).all()

    @staticmethod
    def obtener_vigentes(fecha_actual):
        return Promocion.query.filter(
            Promocion.estado == True,
            Promocion.fecha_inicio <= fecha_actual,
            Promocion.fecha_fin >= fecha_actual
        ).all()

    @staticmethod
    def agregar(promocion):
        from app import db
        db.session.add(promocion)

    @staticmethod
    def guardar():
        from app import db
        db.session.commit()
