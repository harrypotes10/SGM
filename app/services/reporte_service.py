from app.repositories.reporte_repository import ReporteRepository
from app.services.cliente_service import intervalo_fechas


class ReporteService:
    @staticmethod
    def inventario():
        return [{'id': p.id, 'codigo': p.codigo, 'nombre': p.nombre,
                 'categoria': p.categoria, 'stock_actual': p.stock_actual,
                 'stock_minimo': p.stock_minimo, 'stock_bajo': p.stock_actual <= p.stock_minimo,
                 'estado': p.estado} for p in ReporteRepository.inventario()]

    @staticmethod
    def ventas(inicio, fin):
        a, b = intervalo_fechas(inicio, fin)
        productos = [{'producto_id': i, 'nombre': n, 'categoria': c, 'unidades': u, 'monto_neto': float(m)}
                     for i, n, c, u, m in ReporteRepository.ventas(a, b)]
        categorias = [{'categoria': c, 'unidades': u, 'monto_neto': float(m)}
                      for c, u, m in ReporteRepository.ventas(a, b, por_categoria=True)]
        return {'por_producto': productos, 'por_categoria': categorias}

    @staticmethod
    def caja(sesion_id):
        s = ReporteRepository.caja(sesion_id)
        if s is None:
            raise LookupError('Sesión de caja no encontrada')
        if s.estado != 'Cerrada':
            raise ValueError('El reporte requiere una sesión cerrada')
        return {'sesion_id': s.id, 'estado': s.estado, 'saldo_inicial': s.saldo_inicial,
                'ventas_efectivo': ReporteRepository.efectivo(sesion_id),
                'ingresos': ReporteRepository.movimientos(sesion_id, 'Ingreso'),
                'egresos': ReporteRepository.movimientos(sesion_id, 'Egreso'),
                'saldo_esperado': s.saldo_esperado, 'saldo_contado': s.saldo_contado,
                'diferencia': s.diferencia}

    @staticmethod
    def clientes_frecuentes(inicio, fin):
        a, b = intervalo_fechas(inicio, fin)
        return [{'cliente_id': i, 'identificacion': doc, 'nombre': n, 'compras': c, 'monto_neto': float(m)}
                for i, doc, n, c, m in ReporteRepository.clientes_frecuentes(a, b)]
