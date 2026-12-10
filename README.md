# SGM — Sistema de Gestión de Minimercado
Universidad Politécnica Salesiana | Ingeniería de Software | Grupo 01

Integrantes: Moreno Isaac y Harry Potes. Backend académico de una sucursal, basado en SRS T02.01 y SDD T02.02. Monolito modular por capas: `controllers` (HTTP/Swagger), `services` (reglas), `repositories` (persistencia), `models` (entidades SQLAlchemy). Flask, Flask-RESTX, PostgreSQL y Alembic. No es un sistema listo para producción.

## Ejecución local (Windows PowerShell)
1. Instalar Python 3.12 y PostgreSQL. Crear una base de desarrollo vacía y un usuario con permisos sobre ella; no usar datos reales.
2. Desde la raíz del repositorio:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```
3. Editar `.env` con valores locales. No publicar ese archivo. No repetir `Copy-Item` si ya existe.
4. Aplicar migraciones existentes y arrancar:
   ```powershell
   .\.venv\Scripts\python.exe -m flask --app run:app db upgrade
   .\.venv\Scripts\python.exe run.py
   ```
5. Abrir `http://127.0.0.1:5000/swagger`. `GET /test-db` comprueba la conexión.

## Pruebas de los aportes
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Las cuatro pruebas de integración usan SQLite temporal en memoria, sin modificar PostgreSQL. Ejecutarlas también en el equipo del grupo y probar manualmente Swagger contra PostgreSQL; no prueban bloqueo concurrente ni migraciones PostgreSQL. Ver [guía y trazabilidad](docs/pruebas-y-trazabilidad.md).

## Servicios añadidos
- `POST /api/clientes/`, `GET /api/clientes/`, `GET /api/clientes/{cliente_id}`; `GET /api/clientes/{cliente_id}/historial?inicio=YYYY-MM-DD&fin=YYYY-MM-DD`.
- `GET /api/reportes/inventario`, `GET /api/reportes/ventas`, `GET /api/reportes/caja/{sesion_id}`, `GET /api/reportes/clientes-frecuentes`.
- `PATCH /api/inventario/productos/{producto_id}/categoria`.
- Caja: rechazo de egreso superior al efectivo disponible; cálculo basado en pagos confirmados.

## Trabajo colaborativo
Consultar Issues y pull requests para los responsables reales, cambios y pruebas. Propuesta de reparto: Harry, módulos originales y revisión de integración; Isaac, clientes, reportes, pruebas de caja y documentación. Registrar contribuciones efectivas con commits propios, no atribuir trabajo ajeno. Declarar asistencia de IA según T02.03.

## Limitaciones de la versión
El código base recibido no implementa autenticación/roles efectivos (recibe usuario_id), ni expone registro de usuarios/productos, generación de etiquetas, consulta de ticket o facturación; tampoco asegura apertura de caja única ante concurrencia ni registra auditoría completa. Revisar además pedidos y recepción, pago informado, manejo de errores, seguridad y requisitos no funcionales. Los informes agrupan por nombre/categoría actuales; fechas en UTC por coherencia con el modelo existente. No hay proveedor fiscal real, HTTPS ni mediciones de rendimiento/disponibilidad verificadas. Usar solo datos ficticios y entorno local hasta resolver seguridad. No afirmar cobertura total de la SRS.

## Documentación del proyecto

El desarrollo del Sistema de Gestión de Minimercado se fundamenta en los documentos elaborados durante las actividades T02.01 y T02.02 de la asignatura Ingeniería de Software.

| Documento | Descripción |
|---|---|
| [SRS - T02.01](docs/SRS-T02.01.pdf) | Especificación de los 24 requerimientos funcionales y 9 requerimientos no funcionales, incluyendo criterios de aceptación. |
| [SDD - T02.02](docs/SDD-T02.02.pdf) | Descripción de la arquitectura, decisiones de diseño, diagramas UML y modelo entidad-relación. |
| [Pruebas funcionales y trazabilidad](docs/pruebas-y-trazabilidad.md) | Matriz de trazabilidad, procedimientos de prueba, resultados obtenidos y declaración de uso de inteligencia artificial. |

La implementación utiliza una arquitectura por capas, organizada como un monolito modular, manteniendo la separación de responsabilidades entre modelos, repositorios, servicios y controladores.

Los requerimientos implementados y pendientes se gestionan mediante GitHub Issues, control de versiones y solicitudes de integración (Pull Requests).