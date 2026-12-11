
from app import db
from app.models.pedido import Pedido


class PedidoRepository:

    @staticmethod
    def obtener_todos():
        return Pedido.query.order_by(
            Pedido.fecha.desc()
        ).all()

    @staticmethod
    def obtener_por_id(pedido_id):
        return Pedido.query.get(pedido_id)

    @staticmethod
    def obtener_por_proveedor_y_fechas(
        proveedor_id,
        fecha_inicio,
        fecha_fin
    ):
        consulta = Pedido.query.filter_by(
            proveedor_id=proveedor_id
        )

        if fecha_inicio is not None:
            consulta = consulta.filter(
                Pedido.fecha >= fecha_inicio
            )

        if fecha_fin is not None:
            consulta = consulta.filter(
                Pedido.fecha <= fecha_fin
            )

        return consulta.order_by(
            Pedido.fecha.desc()
        ).all()

    @staticmethod
    def agregar(registro):
        db.session.add(registro)

    @staticmethod
    def guardar():
        db.session.commit()

    @staticmethod
    def revertir():
        db.session.rollback()
