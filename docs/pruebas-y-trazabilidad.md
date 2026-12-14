# Pruebas funcionales y trazabilidad

Proyecto: Sistema de Gestión de Minimercado (SGM) | UPS | Grupo 01  
Actividad: T02.03 — Construcción de aplicación de software.  
Actualización: 14 de diciembre de 2026.  
Versión de código verificada: `2910d70`, rama `main` (antes de este cambio documental).

## 1. Resultados de la integración final

Entorno de ejecución informado: Windows, Python 3.12, Flask, PostgreSQL 17 y Visual Studio Code. Las pruebas automatizadas se ejecutan con SQLite en memoria; los comandos de migración utilizan PostgreSQL de desarrollo.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Resumen observado en la terminal del estudiante el 14/12/2026:

```text
Ran 27 tests in 12.848s

OK
```

| Archivo | Casos definidos | Resultado del conjunto |
|---|---:|---|
| `tests/test_autorizacion_roles.py` | 6 | Aprobado |
| `tests/test_clientes_reportes_caja.py` | 4 | Aprobado |
| `tests/test_comprobantes.py` | 8 | Aprobado |
| `tests/test_etiquetas_pdf.py` | 4 | Aprobado |
| `tests/test_usuarios_auth.py` | 5 | Aprobado |
| **Total** | **27** | **27 aprobadas, 0 fallidas** |

Los conteos corresponden a los métodos de prueba del ZIP final y al resultado global observado. No son porcentajes de cobertura de código ni de cumplimiento de la SRS.

### PostgreSQL y control de versiones

- `flask --app run:app db current`: `b93f04a6c217 (head)`, con contexto PostgreSQL.
- `flask --app run:app db heads`: `b93f04a6c217 (head)`.
- Seis archivos de migración en el repositorio; la revisión de base y la última revisión disponible coinciden.
- `git status`: rama `main` sincronizada con `origin/main`, árbol limpio antes de editar la documentación.
- Advertencias no bloqueantes: `DeprecationWarning` por `datetime.utcnow()` y `LegacyAPIWarning` por `Query.get()`. Su actualización queda como mejora de mantenimiento.

Fuente: captura de la terminal del estudiante del 14/12/2026 y revisión del ZIP actualizado del repositorio. Las pruebas manuales anteriores no se contabilizan como nuevas ejecuciones de esa fecha.

## 2. Matriz de trazabilidad funcional (SRS T02.01)

Las rutas se indican sin el prefijo `/api/`. Los estados distinguen implementación, evidencia de casos concretos y verificaciones pendientes; no certifican cumplimiento íntegro.

| ID | Requisito | Servicio principal | Evidencia y alcance |
|---|---|---|---|
| RF-01 | Usuarios y autenticación | POST auth/login; GET/POST usuarios/; PATCH usuarios/{usuario_id}/estado | Automatizada: altas, duplicados, hash, desactivación y revocación. |
| RF-02 | Registro de productos | POST inventario/productos | Manual: alta 201; código duplicado y precio negativo 400. |
| RF-03 | Configuración y stock mínimo | GET/POST configuracion/; PATCH inventario/productos/{producto_id}/stock-minimo | Automatizada y manual: cambio del mínimo, alertas y permisos; configuración comercial consultada. |
| RF-04 | Proveedores | GET/POST proveedores/; mantenimiento por ID | Servicio presente; falta acreditar todos los casos específicos de aceptación. |
| RF-05 | Registro de pedidos | POST pedidos/ | Manual: pedido con dos productos, rechazo de cantidad cero. |
| RF-06 | Historial de pedidos | GET pedidos/proveedor/{proveedor_id} | Manual: proveedor e intervalo de fechas. |
| RF-07 | Consulta de stock y alertas | GET inventario/productos; GET inventario/alertas | Automatizada: alerta por umbral y permisos; consulta disponible. |
| RF-08 | Recepción de mercancía | POST inventario/pedidos/{pedido_id}/recepciones | Manual: parcial, total, exceso y cancelado. Duplicación durante pedido pendiente y concurrencia sin verificar. |
| RF-09 | Etiquetas de productos | GET inventario/productos/{producto_id}/etiqueta.pdf | Automatizada y manual: descarga, permisos, errores; decodificación digital previa. Impresión/lector físico sin acreditar. |
| RF-10 | Ajustes de inventario | POST inventario/productos/{producto_id}/ajustes | Servicio y permisos presentes; falta completar evidencia de auditoría y concurrencia. |
| RF-11 | Registro de ventas | POST ventas/ | Automatizada y manual: venta, stock y pago. Concurrencia y fallos de persistencia no acreditados. |
| RF-12 | Promociones y descuentos | GET/POST promociones/; aplicación en ventas | Automatizada y manual: límites, fechas y mayor descuento entre 10 % y 15 %. |
| RF-13 | Ticket de venta | GET ventas/{venta_id}/ticket | Automatizada y manual: consulta, total, datos históricos de nuevas ventas; impresión física no implementada. |
| RF-14 | Facturación simulada | GET/POST ventas/{venta_id}/factura | Automatizada y manual: autorización, reintento y errores. Sin SRI ni historial separado de intentos. |
| RF-15 | Apertura de caja | POST caja/abrir | Automatizada: apertura y rechazo de segunda apertura secuencial. Concurrencia sin acreditar. |
| RF-16 | Registro y validación de pago | POST ventas/ con importe_recibido | Automatizada y manual: importe exacto, rechazo sin cambios, métodos admitidos. |
| RF-17 | Arqueo y cierre de caja | POST caja/cerrar | Automatizada y manual histórica: saldo esperado, contado, diferencia y bloqueo de venta posterior. |
| RF-18 | Ingresos y egresos | POST caja/movimientos | Automatizada y manual histórica: movimientos, límite de efectivo y permiso de administrador. |
| RF-19 | Registro de clientes | GET/POST clientes/; GET clientes/{cliente_id} | Automatizada y manual histórica: alta, duplicado e inexistente; venta anónima. |
| RF-20 | Historial de compras | GET clientes/{cliente_id}/historial | Automatizada y manual histórica: filtros y compras; acceso administrativo. |
| RF-21 | Reporte de inventario | GET reportes/inventario | Automatizada y manual histórica: stock y alerta. Repetir reporte tras recepción para evidencia integral. |
| RF-22 | Reporte de ventas | GET reportes/ventas | Automatizada y manual histórica: productos/categorías, cantidades y netos; clasificación actual. |
| RF-23 | Reporte de cierre de caja | GET reportes/caja/{sesion_id} | Automatizada y manual histórica: sesión cerrada, saldo y diferencia. |
| RF-24 | Clientes frecuentes | GET reportes/clientes-frecuentes | Automatizada y manual histórica: compras confirmadas, excluye ventas anónimas. |

## 3. Trazabilidad de requerimientos no funcionales

| ID | Aspecto | Estado de verificación |
|---|---|---|
| RNF-01 | Rendimiento | No se ha medido el percentil exigido (95 % en máximo 2 s). El tiempo de unittest no es una prueba de carga. |
| RNF-02 | Disponibilidad | No se ha medido el 99 % mensual. |
| RNF-03 | Control de acceso | Pruebas de autenticación, roles, permisos y actor derivado del token aprobadas. Sin control individual de propiedad de todos los recursos. |
| RNF-04 | Protección de credenciales | Hash de contraseñas y tokens firmados; HTTPS no verificado. |
| RNF-05 | Integridad transaccional | Rechazo de pago incorrecto sin cambios comprobado en SQLite; falta prueba de fallo durante persistencia y concurrencia en PostgreSQL. |
| RNF-06 | Respaldo y restauración | No acreditado. |
| RNF-07 | Usabilidad | No acreditada evaluación con cinco usuarios. |
| RNF-08 | Compatibilidad | Falta validación sistemática de Chrome y Edge. |
| RNF-09 | Auditoría | Registro de algunos eventos de usuarios y movimientos; auditoría completa de cierres/ajustes y retención sin acreditar. |

## 4. Evidencias de pruebas de los integrantes

- [Issue #7: pedidos y recepciones; incluye RF-02](pruebas/evidencias_issue_7.md): evidencias manuales del 10 y 11/12 y registros complementarios. Incluye creación de productos y pedidos, filtros, recepción parcial/total, rechazo de excesos y cancelados. No acredita duplicación de una operación durante un pedido pendiente.
- [Issue #8: RF-03, RF-12 y RF-16](pruebas/evidencias_issue_8_rf03_rf12_rf16.md): resultado de 27 pruebas del 13/12 y evidencias manuales de stock mínimo, mayor promoción y pago exacto. Los códigos HTTP de tarjeta y transferencia no están documentados allí; se registraron ventas confirmadas.
- Aportes de Isaac: el 10/12 se registraron cuatro pruebas iniciales aprobadas (0.750 s), posteriormente 14 con autorización, 18 con etiquetas y 24 con comprobantes (11.121 s). Se verificó en Swagger acceso sin token (401), permiso insuficiente (403), consultas autorizadas (200), ticket y facturación simulada; se obtuvo una etiqueta PDF y se comprobó digitalmente su código de barras. Estos resultados son históricos, no nuevas ejecuciones del 14/12.
- Integración del 14/12: 27 pruebas aprobadas, migración vigente y árbol limpio sobre `main`. Los tres casos adicionales se concentran en RF-03, RF-12 y RF-16; RF-02 y RF-05/06/08 se sustentan además en evidencias manuales, no en una nueva suite específica de pedidos.

## 5. Guía de reproducción de pruebas manuales (versión actual)

Usar una base de desarrollo con datos ficticios, migrada y con usuarios de prueba. No eliminar ni alterar datos existentes para reproducir pruebas. Iniciar la aplicación con `run.py` y abrir Swagger en `http://127.0.0.1:5000/swagger`. Autenticarse con el perfil requerido y pulsar Authorize con `Bearer ` seguido del token. No conservar contraseñas ni tokens en evidencias.

### Caja, clientes, ventas y reportes

Escenario de referencia: producto activo con precio USD 3, stock inicial 10, sin promociones, una caja de prueba y un cliente nuevo. Los IDs son los devueltos por el sistema. Los importes deben adaptarse si cambia el catálogo.

1. Como cajero, `POST /api/caja/abrir` con `{"saldo_inicial":20}` → 201. Guardar ID S; repetir apertura con el mismo usuario → rechazo esperado 400.
2. Como cajero, `POST /api/clientes/` con `{"nombre":"Cliente Demo","identificacion":"DEMO-C001"}` → 201; guardar C. Repetir → 409. Consulta por ID → 200.
3. Como cajero, `POST /api/ventas/` con `{"sesion_caja_id":S,"cliente_id":C,"metodo_pago":"Efectivo","importe_recibido":6,"detalles":[{"producto_id":P,"cantidad":2}]}` → 201. Para una unidad con tarjeta, importe 3; una tercera venta anónima con transferencia, importe 3 y sin `cliente_id`. No repetir ventas válidas. Probar un importe incorrecto por separado → 400 sin cambio de stock.
4. Como administrador, `POST /api/caja/movimientos` con `{"sesion_caja_id":S,"tipo":"Ingreso","concepto":"Cambio","importe":10}` → 201; egreso 5 → 201; egreso 100 → 400.
5. Como cajero, `POST /api/caja/cerrar` con `{"sesion_caja_id":S,"saldo_contado":29}` → 200; saldo esperado 20+6+10-5=31; diferencia -2. Venta posterior con la sesión cerrada → 400.
6. Como administrador, consultar reportes y el historial del cliente. Si solo se realizaron las ventas indicadas, stock final 6, ventas 4 unidades/USD 12, cliente identificado 2 compras/USD 9. Usar `inicio` y `fin` en UTC cuando corresponda; ajustar a los datos reales. El efectivo de ventas es USD 6 y la diferencia de caja -2.

Los símbolos S, C y P del ejemplo se sustituyen por enteros reales antes de enviar el JSON. En caja, ventas y recepciones, el usuario se toma del token; no se necesita indicar `usuario_id`.

### Productos, pedidos y promociones

Reproducir los escenarios detallados en los dos documentos de evidencias de Issues #7 y #8. Verificar además la consulta de proveedor y movimientos. En pedidos, usar `fecha_inicio` y `fecha_fin` para filtrar por proveedor. No confundir una recepción adicional después de completar un pedido con una prueba de idempotencia mientras permanece pendiente.

### Autorización y comprobantes

- Sin token, consultar un reporte → 401. Con token de cajero → 403; con administrador → 200. Probar suplantación de `usuario_id` → 403. El ingreso/egreso es administrativo.
- Administrador o bodeguero: descargar `GET /api/inventario/productos/{producto_id}/etiqueta.pdf` → 200 y PDF descargable; cajero → 403. Verificar código, nombre y precio vigente sin promociones; producto inactivo o código no representable → 422; inexistente → 404.
- Administrador o cajero: consultar `GET /api/ventas/{venta_id}/ticket` → 200 para una venta confirmada. Repetir consulta y comprobar número, productos y total estables, sin duplicar venta.
- En una venta nueva sin factura, enviar `POST /api/ventas/{venta_id}/factura` con `{"simulated_result":"rechazada"}`, luego con `{"simulated_result":"autorizada"}`; ambos → 200, misma factura. Repetir autorización → mismo identificador; revertir a rechazo → 409. Consultar con GET → 200. Venta inexistente → 404. Facturación solo académica.

Esta sección es un procedimiento reproducible, no una declaración de nuevas pruebas ejecutadas. Los resultados reales anteriores están en las secciones 1 y 4 y en los anexos de evidencias.

## 6. Declaración de uso de inteligencia artificial

Herramienta utilizada por Isaac: ChatGPT (OpenAI). Se utilizó como apoyo para propuestas de código, comprensión de errores, configuración, pruebas, control de versiones y redacción técnica. Se integraron y probaron los cambios en el entorno local del estudiante. Los resúmenes de consultas no son transcripciones literales de prompts.

| Consulta resumida | Aporte y revisión realizada |
|---|---|
| Implementar clientes y reportes por capas | Propuestas de servicios, repositorios y controladores; incorporación de categoría de producto mediante migración para RF-22. |
| Configurar PostgreSQL, Git y pruebas | Instrucciones de instalación, migración y uso de Git; verificación con terminal y Swagger. |
| Implementar autenticación y autorización | Propuestas de hash, tokens, revocación y control de permisos; comprobación de respuestas 401/403 y actor autenticado. |
| Generar etiquetas PDF | Propuesta con ReportLab y Code 128; verificación de descarga y decodificación digital. |
| Implementar tickets y facturación simulada | Separación de reglas de comprobantes y adaptador local, persistencia histórica y pruebas de reintento. |
| Corregir pruebas fallidas de comprobantes | Se detectó una clave de pruebas demasiado corta; se corrigió únicamente la configuración de test y se repitió la suite hasta obtener 24 aprobadas. |
| Actualizar documentación final | Revisión de rutas, cambios de ambos integrantes y resultados reales del 14/12; distinción entre evidencia, planes y limitaciones. |

## 7. Limitaciones y siguientes verificaciones

La aprobación del conjunto de pruebas y la integración en `main` respaldan los escenarios ejecutados, no el cumplimiento total de la SRS. Mantener identificadas las verificaciones pendientes de la matriz, especialmente concurrencia real en PostgreSQL, seguridad de despliegue y auditoría. El sistema es un backend académico: no dispone de interfaz final de usuario, impresión física de tickets ni facturación fiscal real. No se han realizado mediciones certificadas de cobertura, rendimiento, disponibilidad o usabilidad.

## 8. Registro histórico de los primeros aportes (10/12/2026)

El siguiente registro se conserva para trazabilidad del desarrollo. Sus cifras y estados corresponden a la etapa inicial; no sustituyen los resultados actuales de las secciones 1 a 4.

### Resultados de las pruebas realizadas

**Fecha de ejecución:** 10 de diciembre de 2026.

**Entorno de desarrollo:** Python 3.12, Flask, PostgreSQL 17, Visual Studio Code y Swagger.

#### Pruebas automatizadas

| Prueba | Resultado |
|---|---|
| test_caja | Aprobada |
| test_clientes_validacion | Aprobada |
| test_historial_y_reportes | Aprobada |
| test_swagger_y_categoria | Aprobada |

Se ejecutaron cuatro pruebas automatizadas en 0.750 segundos, obteniendo un resultado satisfactorio, sin errores ni fallos.

#### Pruebas funcionales

| Operación | Código HTTP obtenido |
|---|---|
| Registro de cliente | 201 Created |
| Validación de cliente duplicado | 409 Conflict |
| Consulta de cliente inexistente | 404 Not Found |
| Registro de ventas | 201 Created |
| Validación de venta incorrecta | 400 Bad Request |
| Consulta del historial de compras | 200 OK |
| Registro de ingresos y egresos | 201 Created |
| Validación de egreso incorrecto | 400 Bad Request |
| Arqueo y cierre de caja | 200 OK |
| Reporte de inventario | 200 OK |
| Reporte de ventas | 200 OK |
| Reporte de cierre de caja | 200 OK |
| Reporte de clientes frecuentes | 200 OK |

#### Verificación de la base de datos y documentación

- Conexión exitosa con PostgreSQL.
- Cuatro migraciones aplicadas correctamente.
- Versión actual de migración: `6ad01c2e8b41 (head)`.
- Documentación Swagger disponible.
- Total de rutas REST documentadas: 28.

Los resultados obtenidos permiten comprobar el funcionamiento de los escenarios evaluados en los módulos de Caja, Clientes y Reportes. Se mantienen pendientes las verificaciones de cobertura de otros requerimientos y los mecanismos de autenticación y autorización por roles.

### Declaración de uso de inteligencia artificial

Herramienta utilizada: ChatGPT (OpenAI).

Durante la construcción de la aplicación se utilizó inteligencia artificial como herramienta de apoyo para la implementación de funcionalidades, resolución de errores, comprensión del código y ejecución de pruebas.

#### Consultas realizadas

A continuación, se presentan resúmenes de las consultas realizadas durante el desarrollo:

¿Como puedo implementar los módulos de clientes y reportes siguiendo la estructura del proyecto?
¿Como puedo realizar mis commits y subir los cambios al repositorio compartido de GitHub?
Ayudame a solucionar el error que aparece al ejecutar las pruebas automatizadas.
¿Como puedo configurar PostgreSQL y conectarlo con el proyecto Flask?
¿Como puedo comprobar que funcionan correctamente los servicios de caja, clientes y reportes mediante Swagger?

#### Aportes de la herramienta

La herramienta proporcionó propuestas de código para los módulos de Clientes y Reportes, validaciones del módulo de Caja, pruebas automatizadas, instrucciones de configuración y documentación técnica.

#### Revisión crítica y validación

Las propuestas fueron incorporadas y revisadas en el entorno de desarrollo local, considerando la arquitectura por capas definida para el proyecto.

Se identificó la necesidad de incorporar la categoría de productos para cumplir el requerimiento RF-22, por lo que se añadió una migración a la base de datos.

Posteriormente, se ejecutaron cuatro pruebas automatizadas, obteniendo resultados satisfactorios. También se verificó la integración con PostgreSQL y se realizaron pruebas funcionales mediante Swagger para comprobar el comportamiento de los servicios.

La inteligencia artificial fue utilizada como apoyo durante el desarrollo. La revisión, ejecución, integración y validación de los cambios se realizaron en el entorno de trabajo del estudiante.
