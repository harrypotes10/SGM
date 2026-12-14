# Evidencias de pruebas – Issue #7
## Pedidos y proveedores

**Proyecto:** Sistema de Gestión de Minimercado (SGM)
**Responsable:** Harry Potes
**Fecha de pruebas:** 10 y 11 de diciembre de 2026

---

## RF-06 – Consulta de pedidos por proveedor y fechas

**Objetivo:** Verificar que el sistema consulte los pedidos de un proveedor específico y respete el intervalo de fechas indicado.

### Prueba 1: Consulta por proveedor

- Proveedor ID: 2
- Resultado: Se obtuvo el pedido correspondiente al proveedor.
- Estado: APROBADO.

### Prueba 2: Filtro por fechas

- Intervalo del 9 al 10 de diciembre de 2026: se obtuvo el pedido registrado el día 10.
- Intervalo del 11 al 12 de diciembre de 2026: se obtuvo una lista vacía (`[]`).
- Resultado: El sistema respeta el intervalo solicitado.
- Estado: APROBADO.

---

## RF-08 – Recepción parcial y total de pedidos

**Objetivo:** Comprobar que las recepciones actualicen el inventario correctamente y que el pedido cambie de estado al completar las cantidades solicitadas.

### Datos iniciales

- Pedido ID: 2
- Producto ID: 1 – Arroz de prueba.
- Cantidad solicitada: 10 unidades.
- Stock inicial: 15 unidades.
- Estado inicial: Pendiente.

### Prueba 1: Recepción parcial

- Cantidad recibida: 5 unidades.
- Stock posterior: 20 unidades.
- Cantidad recibida acumulada: 5 de 10.
- Estado del pedido: Pendiente.
- Resultado: APROBADO.

### Prueba 2: Recepción total

- Cantidad recibida adicional: 5 unidades.
- Cantidad recibida acumulada: 10 de 10.
- Stock final: 25 unidades.
- Estado del pedido: Recibido.
- Resultado: APROBADO.

### Prueba 3: Intento de recepción adicional

Se intentó registrar una unidad adicional después de completar el pedido.

Respuesta del sistema:

```json
{
  "message": "El pedido ya fue recibido completamente"
}
```

- Resultado: El sistema rechazó la recepción adicional.
- Estado: APROBADO.

---

## Resumen de resultados

| Requisito | Resultado |
|---|---|
| RF-06 – Consulta por proveedor y fechas | APROBADO |
| RF-08 – Recepción parcial | APROBADO |
| RF-08 – Recepción total | APROBADO |
| RF-08 – Rechazo de recepción adicional | APROBADO |

**Conclusión:** Las pruebas realizadas para RF-06 y RF-08 fueron satisfactorias. Se verificó la consulta de pedidos por proveedor y fechas, así como la actualización del inventario durante las recepciones parciales y totales.

## RF-05 – Creación y validación de pedidos

**Estado:** Aprobado en pruebas manuales.

### Prueba 1. Crear pedido con dos productos

**Solicitud:** `POST /api/pedidos/`

```json
{
  "proveedor_id": 2,
  "detalles": [
    {
      "producto_id": 1,
      "cantidad_solicitada": 10
    },
    {
      "producto_id": 2,
      "cantidad_solicitada": 8
    }
  ]
}
```

**Resultado obtenido:** Pedido registrado correctamente.

- ID del pedido: 3.
- Proveedor: 2.
- Estado inicial: Pendiente.
- Arroz de prueba: 10 unidades.
- Azúcar de prueba: 8 unidades.
- Total: USD 23,00.

### Prueba 2. Rechazar cantidad cero

**Solicitud:** `POST /api/pedidos/`

```json
{
  "proveedor_id": 2,
  "detalles": [
    {
      "producto_id": 1,
      "cantidad_solicitada": 0
    }
  ]
}
```

**Resultado obtenido:**

```json
{
  "mensaje": "La cantidad solicitada debe ser un entero mayor que cero"
}
```

El sistema rechazó correctamente la solicitud y no permitió registrar una cantidad igual a cero.

### Conclusión

Se verificó la creación de pedidos con proveedor y dos productos, el estado inicial Pendiente y la validación de cantidades positivas. Los dos criterios de aceptación probados fueron satisfactorios.

**Evidencia:** respuestas de Swagger correspondientes a la creación del pedido ID 3 y al rechazo de cantidad cero.

### Prueba 4. Impedir recepción de pedidos cancelados

**Estado:** Aprobado.

**Pedido utilizado:** ID 3, estado Cancelado.

**Solicitud:** `POST /api/inventario/pedidos/3/recepciones`

**Resultado obtenido:** HTTP 400 – BAD REQUEST.

```json
{
  "message": "No se puede recibir mercaderia de un pedido cancelado"
}
```

**Conclusión:** el sistema rechazó correctamente la recepción y evitó registrar nuevas unidades para el pedido cancelado.

**Evidencia:** respuesta HTTP 400 obtenida en Swagger.

---

# Evidencias de pruebas – Issue #8

## RF-02 – Registro de productos

**Objetivo:** Verificar que el sistema permita registrar productos válidos y rechace códigos duplicados y precios negativos.

### Prueba 1. Registrar producto válido

**Solicitud:** `POST /api/inventario/productos`

**Datos enviados:**
- Código: PROD-003.
- Nombre: Aceite de prueba.
- Categoría: Abarrotes.
- Precio de compra: USD 2,00.
- Precio de venta: USD 2,50.
- Stock actual: 10.
- Stock mínimo: 5.

**Resultado obtenido:** HTTP 201 – CREATED.

El producto fue registrado correctamente con ID 3.

**Estado:** APROBADO.

### Prueba 2. Rechazar código duplicado

Se intentó registrar nuevamente el producto utilizando el código PROD-003.

**Resultado obtenido:** HTTP 400 – BAD REQUEST.

```json
{
  "message": "Ya existe un producto con ese codigo"
}
```

El sistema impidió el registro de un producto con un código existente.

**Estado:** APROBADO.

### Prueba 3. Rechazar precio negativo

Se intentó registrar un producto con precio de venta de -5.

**Resultado obtenido:** HTTP 400 – BAD REQUEST.

```json
{
  "message": "Los precios no pueden ser negativos"
}
```

El sistema rechazó correctamente los precios negativos.

**Estado:** APROBADO.

### Conclusión

Las tres pruebas manuales del requisito RF-02 fueron satisfactorias. Se comprobó el registro de productos válidos y el rechazo de códigos duplicados y precios negativos mediante Swagger.

**Evidencia:** respuestas HTTP obtenidas durante las pruebas del servicio REST.

## RF-08 – Recepción parcial y total (Pedido ID 4)

**Pedido utilizado:** ID 4
**Proveedor:** ID 2
**Fecha de creación:** 2026-12-14
**Estado inicial:** Pendiente
**Detalle de pedido:** ID 5
**Producto:** ID 1
**Cantidad solicitada:** 4 unidades
**Cantidad recibida inicialmente:** 0 unidades.

### Prueba 1. Recepción parcial y registro de ubicación

**Solicitud:** `POST /api/inventario/pedidos/4/recepciones`

**Datos enviados:**

```json
{
  "detalle_pedido_id": 5,
  "cantidad": 2,
  "ubicacion": "Estanteria A-01"
}
```

**Resultado:** HTTP 201 – CREATED.

**Respuesta:**

```json
{
  "id": 9,
  "pedido_id": 4,
  "usuario_id": 2
}
```

**Verificación posterior en PostgreSQL:**

- Recepción ID: 9.
- Fecha: 2026-12-14 02:53:20.877879.
- Pedido: 4.
- Detalle de recepción ID: 9.
- Cantidad: 2.
- Ubicación: Estanteria A-01.
- Detalle de pedido: 5.

**Resultado: APROBADO.** Se verificó que la fecha se genera automáticamente y que la cantidad y ubicación quedan almacenadas correctamente.

### Prueba 2. Recepción de las unidades restantes

Se registraron las 2 unidades pendientes mediante una segunda solicitud de recepción.

**Solicitud:** `POST /api/inventario/pedidos/4/recepciones`

**Datos enviados:**

```json
{
  "detalle_pedido_id": 5,
  "cantidad": 2,
  "ubicacion": "Estanteria A-01"
}
```

**Resultado:** HTTP 201 – CREATED.

**Respuesta:**

```json
{
  "id": 10,
  "pedido_id": 4,
  "usuario_id": 2
}
```

**Resultado: APROBADO.** Se registró la segunda recepción, completando las 4 unidades solicitadas.

### Prueba 3. Rechazo de recepción adicional

Se intentó registrar una unidad adicional después de completar el pedido.

**Solicitud:** `POST /api/inventario/pedidos/4/recepciones`

**Datos enviados:**

```json
{
  "detalle_pedido_id": 5,
  "cantidad": 1,
  "ubicacion": "Estanteria A-01"
}
```

**Resultado:** HTTP 400 – BAD REQUEST.

**Respuesta:**

```json
{
  "message": "El pedido ya fue recibido completamente"
}
```

**Resultado: APROBADO.** El sistema impidió registrar más unidades una vez completada la recepción.

### Prueba 4. Verificación final del pedido y del inventario

Consulta realizada directamente en PostgreSQL.

**Resultados:**

- Pedido ID: 4.
- Estado: Recibido.
- Cantidad recibida: 4.
- Stock actual del producto ID 1: 33 unidades.

**Resultado: APROBADO.** Se verificó que el pedido cambió a estado Recibido, que la cantidad recibida coincide con la solicitada y que el inventario refleja las recepciones registradas.

### Conclusión actualizada de RF-08

Las pruebas comprobaron las recepciones parciales y totales, el registro automático de la fecha, el almacenamiento de la ubicación, la actualización del inventario y el rechazo de recepciones adicionales cuando el pedido ya está completo.

**Limitación:** no se realizó una prueba específica de duplicación de una misma operación mientras el pedido permanecía pendiente. Ese escenario no se considera probado.
