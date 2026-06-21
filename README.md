# ⚜PARFVMSS⚜ – Marketplace Local Colaborativo

**⚜PARFVMSS⚜** es una plataforma web tipo *mercadito local de perfumes* para compra/venta dentro de la comunidad.  
Permite publicar productos, gestionar un carrito de compras, pagar con MercadoPago, generar facturas en PDF y administrar a los usuarios con distintos roles.

Proyecto desarrollado por **3 estudiantes de la Tecnicatura Universitaria en Programación – UTN FRA** como trabajo integrador para la materia Programación IV, docente Ing. Tevez, Emanuel.

---

## 🎯 Objetivo

Construir un **marketplace local colaborativo** que combine:

- Publicación de productos por parte de vendedores verificados.
- Gestión de compras con carrito y pedidos.
- Pagos digitales integrados (MercadoPago).
- Generación de comprobantes en PDF.
- Módulos administrativos para gestionar usuarios, productos y estadísticas básicas.

---

## 🧱 Stack Tecnológico

- **Backend & Frontend web:** Django 4.x
- **Templating:** Django Templates + Bootstrap 5
- **API REST:** Django REST Framework + JWT (SimpleJWT)
- **Base de datos:** SQLite (dev) / PostgreSQL (producción compatible via `dj-database-url`)
- **Pagos:** SDK oficial de MercadoPago
- **Generación de PDFs:** ReportLab
- **Notificaciones / Automatización:** Bot de Telegram para presupuestos
- **Autenticación social / validación de email:** django-allauth

---

## 🔐 Módulo de Usuarios y Autenticación

- Registro y login de usuarios mediante Django + allauth.
- Confirmación de email para considerar a un usuario como **comprador/vendedor verificado**.
- Roles principales manejados por grupos/permisos:
  - **Comprador**
  - **Vendedor**
  - **Admin local**
- Modelo de perfil asociado al usuario:
  - Avatar
  - Domicilio / datos básicos
- Endpoints REST (DRF) para:
  - Listar usuarios (con permisos)
  - Obtener perfil del usuario autenticado
- Autenticación vía **JWT** para la API:
  - `/api/token/`
  - `/api/token/refresh/`

---

## 📦 Catálogo de Productos

- Modelo `Product` con:
  - Usuario propietario (vendedor)
  - Nombre, descripción (según diseño del TP)
  - Precio
  - Otros atributos específicos del dominio (ej: tipo, género, presentación)
  - Imagen (almacenada en `media/`)
- CRUD completo desde la web:
  - Crear, editar, eliminar (sólo vendedor dueño o admin_local)
  - Listado con filtros:
    - Búsqueda por nombre/descripcion
    - Filtros por tipo / género / etc.
- API REST de productos:
  - Endpoints DRF para listar, detallar y administrar productos (según permisos)
  - Serializers y permisos personalizados para respetar los roles

> La idea es que los productos funcionen como “paradas” del mercadito local, donde distintos vendedores cargan sus ofertas.

---

## 🛒 Carrito, Pedidos y Pagos (MercadoPago)

Módulo de **e-commerce** completo:

- **Carrito de compras:**
  - Cada usuario autenticado tiene un carrito asociado.
  - Agregar / quitar productos.
  - Cálculo automático de subtotales y total.
- **Pedidos:**
  - Al confirmar el carrito se genera un `Pedido` con:
    - Usuario comprador
    - Ítems (producto, cantidad, precio)
    - Estado del pedido (ej: pendiente, pagado)
- **Integración con MercadoPago:**
  - Uso del SDK oficial.
  - Creación de **preferencia de pago** desde el backend.
  - Redirección al checkout de MercadoPago.
  - URLs de retorno configurables para recibir el resultado del pago.
- **API REST:**
  - Endpoints para manejar el flujo de carrito y pedidos también desde clientes externos (por ejemplo, una futura app mobile).

---

## 📄 Facturación en PDF

- Generación de **facturas en PDF** a partir de un pedido confirmado.
- Implementado con **ReportLab**:
  - Logo / encabezado básico del comercio.
  - Datos del comprador.
  - Listado de productos, cantidad y precio unitario.
  - Total de la operación.
- Los PDFs se generan bajo demanda y pueden ser descargados desde la web.
- Preparado para, en una etapa siguiente, automatizar envío por mail del comprobante al cliente.

---

## 💬 Comunicación: Chat y Comentarios

- Modelo `ChatMessage` preparado para gestionar mensajes entre usuarios.
- Vista y template de chat web básico para probar interacción.
- Sistema de comentarios tipo “foro simple” sobre productos:
  - Los usuarios pueden dejar opiniones / consultas asociadas a un producto.
- Arquitectura pensada para evolucionar a:
  - Chat en tiempo real con Django Channels y WebSockets.
  - Sección de foro comunitario más amplia.

---

## 📊 Administración y Panel Interno

- **Django Admin** habilitado para:
  - Usuarios y perfiles
  - Productos
  - Carritos, pedidos e ítems de pedido
  - Comentarios y mensajes
- Vista de **resumen estadístico** (Summary) que muestra:
  - Cantidad de usuarios
  - Cantidad de productos
  - Cantidad de presupuestos / pedidos (según módulo)
- Base para un futuro dashboard más visual (gráficos, filtros, etc.)

---

## 🤖 Integraciones Externas

- **Bot de Telegram**:
  - Envío de información de presupuestos a un chat de Telegram.
  - Útil como canal rápido de notificación para administradores / vendedores.
- **MercadoPago**:
  - Integración directa con la API oficial.
  - Posibilidad de extender medios de pago, cuotas, etc.

---

## 🚀 Puesta en Marcha (entorno local)

### 1. Clonar el repositorio

```bash
git clone https://github.com/usuario/Littlemarket_grupo17.git
cd Littlemarket_grupo17
````

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Variables de entorno

Configurar (por ejemplo en un `.env` o variables del sistema):

* `SECRET_KEY`
* `DEBUG` (1 para desarrollo)
* `DATABASE_URL` (opcional, si se usa PostgreSQL)
* Credenciales de **MercadoPago**
* Tokens y chat ID de **Telegram** (si se usa ese módulo)

### 4. Migraciones y usuario administrador

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Ejecutar el servidor de desarrollo

```bash
python manage.py runserver
```

La aplicación quedará disponible en `https://littlemarket-grupo17-0tjy.onrender.com/`.

---

## 🧩 API REST (visión general)

La API REST está construida con **Django REST Framework** e incluye, entre otros:

* Autenticación con JWT:

  * `POST /api/token/`
  * `POST /api/token/refresh/`
* Usuarios:

  * Listado / detalle (según permisos y rol)
  * Perfil del usuario autenticado
* Productos:

  * `GET /api/products/`
  * `GET /api/products/<id>/`
  * Endpoints de creación/edición para vendedores/autorizados
* Carrito y pedidos:

  * Endpoints para:

    * Agregar productos al carrito
    * Ver el carrito
    * Confirmar pedido
  * Integración con el flujo de pago de MercadoPago

> Esto permite que en un futuro se conecte una app mobile u otro frontend usando HTTP y tokens JWT.

---

## 🛠️ Trabajo Futuro y Posibles Extensiones

Aunque el proyecto cumple con el núcleo de un **marketplace local con pagos, facturación y administración**, quedan varias líneas de mejora planificadas:

* Chat en tiempo real con **Django Channels** (WebSockets).
* Módulo de **mapas y puntos de encuentro** (Leaflet.js):
  * Asociar ubicación a productos y vendedores.
  * Ver en un mapa los puntos de retiro.
* Sistema de **reputación** (puntajes y opiniones por usuario/vendedor).
* Gestión de **denuncias** (fraudes, productos prohibidos).
* Módulo de **scraping** para comparar precios con otros sitios públicos.
* Cliente mobile que consuma la API (Android, por ejemplo).
---

## 👩‍💻 Equipo

Proyecto desarrollado por estudiantes de la
*Tecnicatura Universitaria en Programación – UTN Facultad Regional Avellaneda.*

* Integrante: Moyano Silva, Yamila Anahí.
* Integrante: Schneider, Mirna Solange
* Integrante: Vasconselo, Lara Angélica
