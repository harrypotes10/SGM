
from app import db
from app.models.sesion_caja import SesionCaja
from app.models.movimiento_caja import MovimientoCaja
from app.models.pago import Pago
from app.models.venta import Venta


class CajaRepository:

    @staticmethod
    def obtener_sesiones():
        return SesionCaja.query.order_by(
            SesionCaja.fecha_apertura.desc()
        ).all()

    @staticmethod
    def obtener_sesion_por_id(sesion_id):
        return SesionCaja.query.get(sesion_id)

    @staticmethod
    def obtener_sesion_para_actualizar(sesion_id):
        return SesionCaja.query.filter_by(
            id=sesion_id
        ).with_for_update().first()

    @staticmethod
    def obtener_sesion_abierta():
        return SesionCaja.query.filter_by(
            estado="Abierta"
        ).first()

    @staticmethod
    def obtener_movimientos(sesion_id):
        return MovimientoCaja.query.filter_by(
            sesion_caja_id=sesion_id
        ).order_by(
            MovimientoCaja.fecha.desc()
        ).all()

    @staticmethod
    def obtener_pagos_efectivo(sesion_id):
        return db.session.query(Pago).join(
            Venta,
            Pago.venta_id == Venta.id
        ).filter(
            Venta.sesion_caja_id == sesion_id,
            Venta.estado == "Confirmada",
            Pago.metodo_pago == "Efectivo"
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
