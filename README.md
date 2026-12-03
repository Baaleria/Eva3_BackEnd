# Eva3_BackEnd
## Ficha de registro de la propuesta
 
| Campo | Detalle |
|---|---|
| **Nombre de la Organización o Plataforma** | Valeria's Vanity |
| **Modelo de Negocio / Giro** | Tienda de cosméticos (skincare, cabello, maquillaje y cuidado de la piel) |
| **Integrantes del Equipo** | Andrea Lara – 28242134-8  |
| **Entidad de Contexto / Agrupación (ORM)** | `Categoria` (Skincare, Cabello, Maquillaje, Cuerpo) |
| **Entidad Principal Gestionable (ORM)** | `Producto` (productos cosméticos) |
| **Propósito de la Sesión (`request.session`)** | Carrito de compras: el usuario agrega productos, modifica cantidades y ve subtotal, IVA (19%) y total antes de confirmar |


 ## Instalación paso a paso
 
**1. Clonar el repositorio**
 
```bash
git clone https://github.com/Baaleria/Eva3_BackEnd.git
cd Eva3_BackEnd
```
 
**2. Crear y activar el entorno virtual**
 
Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```
 
macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
 
**3. Instalar las dependencias**
 
```bash
pip install -r requirements.txt
```
 
**Configuración de MySQL (AlwaysData) con `.env`**

Antes de ejecutar las migraciones, crear la base MySQL y su usuario en AlwaysData. Copiar `.env.example` a `.env` en la raíz del proyecto, junto a `manage.py`. Si `.env` ya existe, conservarlo.

Completar únicamente en `.env` estas variables con los datos propios:

- `SECRET_KEY`: clave privada de Django.
- `DEBUG`: `True` para desarrollo o `False` para desactivarlo.
- `USE_PYMYSQL`: `1` para usar PyMySQL.
- `MYSQL_DATABASE`: nombre de la base de datos.
- `MYSQL_USER`: usuario con acceso a la base.
- `MYSQL_PASSWORD`: contraseña de ese usuario.
- `MYSQL_HOST`: servidor MySQL indicado por AlwaysData.
- `MYSQL_PORT`: puerto indicado por AlwaysData, normalmente `3306`.

No publicar `.env` ni escribir credenciales reales en otros archivos. `.env.example` contiene solo valores ficticios. `.env`, `db.sqlite3` y `datos_catalogo.json` están excluidos por `.gitignore`.

Si se cambia una instalación que todavía usa SQLite, antes de cambiar la configuración respaldar el catálogo y conservar `db.sqlite3`:

```bash
python -X utf8 manage.py dumpdata catalogo -o datos_catalogo.json
```

Con MySQL configurado, ejecutar en este orden:

```bash
python manage.py check
python manage.py migrate
python manage.py loaddata datos_catalogo.json
python manage.py poblar_datos
```

Omitir `loaddata` si no se creó el respaldo. `poblar_datos` restablece los productos de prueba y crea los usuarios y el grupo Vendedores. Si falla la conexión o la versión de la base, detenerse y revisar el error antes de continuar.

**4. Crear la base de datos**
 
```bash
python manage.py migrate
```
 
**5. Cargar los datos de prueba**
 
```bash
python manage.py poblar_datos
```
 
Este comando crea 4 categorías, 8 productos y los usuarios de prueba (`admin` y `cliente`).
 
**6. Iniciar el servidor**
 
```bash
python manage.py runserver
```
 
Abrir en el navegador: http://127.0.0.1:8000/
 
---
 
## Credenciales de prueba
 
| Rol | Usuario | Contraseña | Acceso |
|---|---|---|---|
| Administrador (staff) | `admin` | `Admin12345!` | Sitio, inventario y Django Admin |
| Cliente | `cliente` | `Cliente12345!` | Catálogo, carrito y compra |
 
También se puede crear una cuenta nueva desde **Registro**, que queda con rol Cliente.
 
---

## API REST y JWT

Con el servidor iniciado, las rutas usan como base `http://127.0.0.1:8000`.

### Endpoints

| Método | Ruta | Función |
|---|---|---|
| GET | `/catalogo/api/productos/` | Lista todos los productos. |
| POST | `/catalogo/api/productos/` | Crea un producto y responde 201. |
| GET | `/catalogo/api/productos/<pk>` | Consulta un producto por su ID. |
| PUT | `/catalogo/api/productos/<pk>` | Actualiza un producto. |
| DELETE | `/catalogo/api/productos/<pk>` | Elimina un producto y responde 204. |
| POST | `/api/token/` | Obtiene los tokens `access` y `refresh`. |
| POST | `/api/token/refresh/` | Obtiene un nuevo `access` usando el `refresh`. |
| GET | `/api-auth/login/` | Formulario de inicio de sesión de DRF. |
| POST | `/api-auth/logout/` | Cierra la sesión de DRF. |

La ruta de detalle del producto no lleva barra final. Si el producto no existe, responde 404. Los datos inválidos en POST y PUT responden 400 con los errores de validación.

### Obtener y usar el token

Enviar un POST a `/api/token/` con el encabezado `Content-Type: application/json` y estas credenciales de prueba:

```json
{
  "username": "cliente",
  "password": "Cliente12345!"
}
```

La respuesta incluye `access` y `refresh`. Para usar el token de acceso, agregar este encabezado a la petición:

```http
Authorization: Bearer <access>
```

Para renovar el acceso, enviar un POST a `/api/token/refresh/` con `Content-Type: application/json` y este cuerpo:

```json
{
  "refresh": "<refresh>"
}
```

En esta etapa la API permite peticiones sin token. JWT está configurado, pero las vistas no usan `IsAuthenticated` ni permisos por grupo.

### JSON de ejemplo para POST y PUT

Enviar a `/catalogo/api/productos/` con POST o a `/catalogo/api/productos/<pk>` con PUT, usando `Content-Type: application/json`:

```json
{
  "codigo": "API-001",
  "nombre": "Crema facial de prueba",
  "categoria": 1,
  "marca": "Marca de prueba",
  "contenido": "50ml",
  "descripcion": "Crema hidratante de prueba",
  "precio": 5990,
  "stock": 10,
  "estado": "DISP",
  "destacado": false,
  "activo": true
}
```

Usar el ID de una categoría existente. Al crear, elegir un código que no esté ocupado. Al editar con PUT, enviar todos los campos obligatorios. El serializer elimina espacios del código, lo convierte a mayúsculas y comprueba su unicidad, excluyendo el propio producto al editar. El precio debe ser mayor que 0. El `slug` es de solo lectura y se genera desde el modelo.

### Página que consume la API

Abrir `/catalogo/consumo-api/`. El botón **Cargar productos** hace GET a la API y muestra código, nombre, marca, precio y stock. El formulario de usuario y contraseña es opcional: obtiene un token y guarda únicamente el `access` en una variable de JavaScript, que se pierde al recargar la página.

Ambos `fetch` usan `credentials: 'omit'`. Si existe un token, la consulta envía `Authorization: Bearer <access>`. Los datos de la tabla se insertan con `textContent` y se muestran mensajes ante errores 401 u otros errores.

### Grupo Vendedores

El comando `python manage.py poblar_datos` crea o reutiliza el grupo **Vendedores**, le asigna únicamente `view_producto` y `view_categoria`, y agrega al usuario `cliente`. Este usuario no es staff ni superusuario. El comando puede repetirse sin duplicar el grupo; también restablece los productos de prueba.

Los permisos del grupo están registrados en Django; las vistas actuales de la API todavía no los aplican.

## Bitácora de prompts

**Herramienta utilizada:** Claude y Chatgpt

### Caso 1: Validación del código único del producto (ORM)

| Caso 1 | Validación del código único del producto |
|---|---|
| **Prompt** | Estoy haciendo una tienda de cosméticos en Django. Mi modelo `Producto` tiene un campo `codigo` con `unique=True` y quiero validarlo en el `ModelForm` con un `clean_codigo`, para que si lo repiten salga un mensaje en el formulario y no un error de la base de datos. El problema es que al editar un producto me dice que el código ya existe, ¿cómo lo soluciono? |
| **Respuesta técnica** | Propuso un método `clean_codigo` en `ProductoForm` que limpia el valor, busca otro producto con ese código y lanza `ValidationError` si existe. Explicó que hay que excluir el propio registro con `exclude(pk=self.instance.pk)`: al crear, `instance.pk` es `None` y no excluye nada, y al editar excluye el producto actual para que no choque consigo mismo. |
| **Adaptación aplicada** | La guía del profesor solo valida el precio (`clean_precio`), así que la mantuve y agregué la validación del código, porque la pauta exige un identificador único validado. Pasé el código a mayúsculas para que `skn-001` y `SKN-001` no cuenten como productos distintos y dejé el mensaje de error en español. |

### Caso 2: Carrito en sesión con POST, CSRF y validación de stock (seguridad)

| Caso 2 | Carrito en sesión seguro |
|---|---|
| **Prompt** | En la guía que nos dio el profe, el carrito agrega, resta y elimina productos con links normales (GET). ¿Eso es seguro? ¿Cómo lo puedo hacer mejor en Django sin cambiar mucho la estructura? Además necesito que no deje agregar más cantidad que el stock que hay. |
| **Respuesta técnica** | Explicó que una petición GET no debe modificar datos, porque un enlace en otro sitio podría ejecutarla y el token CSRF no protege los GET. Recomendó usar formularios POST con `{% csrf_token %}`, limitar las vistas con `@require_POST`, marcar `request.session.modified = True` al cambiar el carrito y comparar la cantidad con `producto.stock` antes de agregar. |
| **Adaptación aplicada** | Mantuve las rutas de la guía (`agregar`, `restar`, `eliminar`, `limpiar`, `checkout`), pero las convertí a POST con CSRF, incluyendo vaciar el carrito y confirmar la compra. El checkout exige sesión iniciada con `@login_required` y vuelve a comprobar el stock antes de confirmar. Calculé el IVA del 19% con enteros (`subtotal * 19 // 100`), porque los precios están en pesos chilenos sin decimales. |

### Caso 3: `select_related` y búsqueda con `Q` (optimización de consultas)

| Caso 3 | Optimización del catálogo y búsqueda multicampo |
|---|---|
| **Prompt** | En mi catálogo cada tarjeta muestra la categoría del producto y me preocupa que haga una consulta por cada uno. Además la pauta pide buscar por título, código y descripción, y el buscador de la guía del profe solo busca en nombre, fabricante y categoría. ¿Cómo hago las dos cosas en Django? |
| **Respuesta técnica** | Indicó que `select_related('categoria')` trae la categoría en la misma consulta mediante un JOIN, evitando una consulta adicional por producto. Para la búsqueda propuso combinar objetos `Q` con el operador OR y el filtro `icontains`, de modo que el texto se busque en varios campos a la vez. También sugirió una lista de valores permitidos para el ordenamiento y usar `Paginator`. |
| **Adaptación aplicada** | Amplié la búsqueda de la guía a código, descripción y marca, además de nombre y categoría. Apliqué `select_related` en el catálogo, el detalle y el inventario, y `list_select_related` en el Django Admin. Mantuve la lista blanca de ordenamientos y la paginación de 6 productos, conservando la búsqueda, la categoría y el orden al cambiar de página. |
