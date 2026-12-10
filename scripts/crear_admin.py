"""Crear el primer administrador en la base local de desarrollo."""
from getpass import getpass
from app import create_app
from app.models.usuario import Usuario
from app.services.usuario_service import UsuarioService, ErrorUsuario


def main():
    app = create_app()
    with app.app_context():
        if Usuario.query.filter(Usuario.rol.ilike('administrador')).first():
            raise SystemExit('Ya existe una cuenta Administrador; no se modifico ninguna cuenta.')
        correo = input('Correo del administrador: ').strip()
        password = getpass('Password nuevo (12 caracteres minimo): ')
        if password != getpass('Confirmar password: '):
            raise SystemExit('Las contrasenas no coinciden.')
        try:
            u = UsuarioService.crear(dict(nombre='Administrador local', correo=correo, password=password, rol='Administrador'))
        except ErrorUsuario as exc:
            raise SystemExit(str(exc)) from None
        print(f'Administrador creado. id={u.id}')


if __name__ == '__main__':
    main()
