"""Politica de acceso HTTP por operacion (SRS RF-01 a RF-24, RNF-03)."""
from flask import g, request
from app.services.usuario_service import UsuarioService, ErrorUsuario

ADMIN = 'administrador'
CAJA = 'cajero'
BODEGA = 'bodeguero'

# Permisos explicitos: sin una entrada, una nueva operacion /api no se habilita.
# El administrador conserva acceso de supervision a las operaciones del grupo.
PERMISOS = {}


def _permitir(ruta, metodos, *roles):
    for metodo in metodos.split():
        PERMISOS[(metodo, ruta)] = frozenset((ADMIN, *roles))


_permitir('/api/usuarios/', 'GET POST')
_permitir('/api/usuarios/<int:usuario_id>/estado', 'PATCH')
_permitir('/api/configuracion/', 'GET POST')
_permitir('/api/proveedores/', 'GET POST', BODEGA)
_permitir('/api/proveedores/<int:proveedor_id>', 'GET PUT PATCH DELETE', BODEGA)
_permitir('/api/pedidos/', 'GET POST', BODEGA)
_permitir('/api/pedidos/<int:pedido_id>', 'GET', BODEGA)
_permitir('/api/pedidos/proveedor/<int:proveedor_id>', 'GET', BODEGA)
_permitir('/api/inventario/productos', 'GET', BODEGA, CAJA)
_permitir('/api/inventario/productos', 'POST')
_permitir('/api/inventario/productos/<int:producto_id>', 'GET', BODEGA, CAJA)
_permitir('/api/inventario/productos/<int:producto_id>/etiqueta.pdf', 'GET', BODEGA)
_permitir('/api/inventario/alertas', 'GET', BODEGA)
_permitir('/api/inventario/movimientos', 'GET', BODEGA)
_permitir('/api/inventario/productos/<int:producto_id>/ajustes', 'POST')
_permitir('/api/inventario/productos/<int:producto_id>/categoria', 'PATCH')
_permitir('/api/inventario/productos/<int:producto_id>/stock-minimo', 'PATCH', BODEGA)
_permitir('/api/inventario/pedidos/<int:pedido_id>/recepciones', 'POST', BODEGA)
_permitir('/api/ventas/', 'GET POST', CAJA)
_permitir('/api/ventas/<int:venta_id>', 'GET', CAJA)
_permitir('/api/ventas/<int:venta_id>/ticket', 'GET', CAJA)
_permitir('/api/ventas/<int:venta_id>/factura', 'GET POST', CAJA)
_permitir('/api/promociones/', 'GET', CAJA)
_permitir('/api/promociones/', 'POST')
_permitir('/api/promociones/<int:promocion_id>', 'GET', CAJA)
_permitir('/api/promociones/<int:promocion_id>/estado', 'PATCH')
_permitir('/api/caja/sesiones', 'GET', CAJA)
_permitir('/api/caja/sesiones/<int:sesion_id>', 'GET', CAJA)
_permitir('/api/caja/sesiones/<int:sesion_id>/movimientos', 'GET', CAJA)
_permitir('/api/caja/abrir', 'POST', CAJA)
_permitir('/api/caja/cerrar', 'POST', CAJA)
_permitir('/api/caja/movimientos', 'POST')  # RF-18: administrador
_permitir('/api/clientes/', 'GET POST', CAJA)
_permitir('/api/clientes/<int:cliente_id>', 'GET', CAJA)
_permitir('/api/clientes/<int:cliente_id>/historial', 'GET')  # RF-20
_permitir('/api/reportes/inventario', 'GET')
_permitir('/api/reportes/ventas', 'GET')
_permitir('/api/reportes/caja/<int:sesion_id>', 'GET')
_permitir('/api/reportes/clientes-frecuentes', 'GET')

# Operaciones cuyo actor debe obtenerse del token, no del JSON.
OPERACIONES_ACTOR = {
    '/api/caja/abrir', '/api/caja/cerrar', '/api/caja/movimientos',
    '/api/ventas/', '/api/inventario/productos/<int:producto_id>/ajustes',
    '/api/inventario/pedidos/<int:pedido_id>/recepciones',
}


def controlar_acceso():
    if not request.path.startswith('/api/') or request.url_rule is None:
        return None
    ruta = request.url_rule.rule
    metodo = 'GET' if request.method == 'HEAD' else request.method
    # OPTIONS automatico no ejecuta reglas de negocio ni devuelve datos.
    if metodo == 'OPTIONS' or (metodo, ruta) == ('POST', '/api/auth/login'):
        return None
    try:
        g.usuario = UsuarioService.autenticar(request.headers.get('Authorization'))
        rol = g.usuario.rol.strip().lower()
        if rol not in PERMISOS.get((metodo, ruta), ()):
            raise ErrorUsuario('Permiso insuficiente.', 403)
        if metodo == 'POST' and ruta in OPERACIONES_ACTOR:
            datos = request.get_json(silent=True)
            if isinstance(datos, dict) and 'usuario_id' in datos:
                uid = datos['usuario_id']
                if type(uid) is not int or uid != g.usuario.id:
                    raise ErrorUsuario('El usuario_id no coincide con el usuario autenticado.', 403)
    except ErrorUsuario as exc:
        return {'message': str(exc)}, exc.codigo
    return None


def datos_con_actor(datos):
    """Copia los datos validados e identifica al actor desde la sesion."""
    return dict(datos, usuario_id=g.usuario.id)
