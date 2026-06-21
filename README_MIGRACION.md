# Mercadito MVP — Guía de Limpieza y Transformación (1 semana)

Este paquete es una **versión limpia** del proyecto `mercadito` extraído del repo del profesor,
lista para subirse a **un nuevo repositorio** y cumplir con el **MVP del Marketplace Local Colaborativo**.

---
## ✅ Qué ya trae el proyecto
- Apps: `users` (API), `products` (API), `chat` (API básica), `scraping` (comparador simulado), `presupuestos` (PDF/Telegram hooks), `core` y `mercadito` (conf).
- Rutas base: `home`, `/api/users/`, `/api/products/`, `/api/presupuestos/`, `/api/scraping/`.
- Estructura DRF en `products.api` y `users.api`.

---
## 🧩 Cambios mínimos necesarios (exactos)

1) **settings.py**
- Asegurate de tener estas apps instaladas:
  ```python
  INSTALLED_APPS = [
      "django.contrib.admin",
      "django.contrib.auth",
      "django.contrib.contenttypes",
      "django.contrib.sessions",
      "django.contrib.messages",
      "django.contrib.staticfiles",
      # 3rd party
      "rest_framework",
      "drf_yasg",
      # apps propias
      "core",
      "products",
      "scraping",
      "users",
      "chat",
      "presupuestos",
  ]
  ```

- Agregá **DRF básico** (opcional pero recomendado):
  ```python
  REST_FRAMEWORK = {
      "DEFAULT_AUTHENTICATION_CLASSES": [
          "rest_framework.authentication.SessionAuthentication",
      ],
      "DEFAULT_PERMISSION_CLASSES": [
          "rest_framework.permissions.IsAuthenticatedOrReadOnly",
      ],
  }
  ```

- Activá **sesiones de 30 min** y el **AutoLogoutMiddleware**:
  ```python
  SESSION_COOKIE_AGE = 1800  # 30 minutos
  MIDDLEWARE += ["core.middleware.AutoLogoutMiddleware"]
  ```

- Variables para **Telegram** y **MercadoPago** (usá .env en producción):
  ```python
  TELEGRAM_BOT_TOKEN = "TU_TOKEN"
  TELEGRAM_CHAT_ID = "TU_CHAT_ID"

  MERCADOPAGO_ACCESS_TOKEN = "TEST-xxxxxxxxxxxxxxxxxxxx"
  ```

- Configurá **STATIC** y **TEMPLATES** si aún no están:
  ```python
  import os
  TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
  STATIC_URL = "static/"
  STATICFILES_DIRS = [BASE_DIR / "static"]
  ```

2) **urls.py**
- Añadí **Swagger**:
  ```python
  from django.contrib import admin
  from django.urls import path, include
  from drf_yasg.views import get_schema_view
  from drf_yasg import openapi
  from rest_framework import permissions
  from products.views import home, compare_prices, compare_prices1

  schema_view = get_schema_view(
      openapi.Info(
          title="Mercadito API",
          default_version="v1",
          description="Documentación del Marketplace Local Colaborativo",
      ),
      public=True,
      permission_classes=[permissions.AllowAny],
  )

  urlpatterns = [
      path("admin/", admin.site.urls),
      path("", home, name="home"),
      path("comparar/", compare_prices, name="compare-prices"),
      path("comparar1/", compare_prices1, name="compare-prices1"),
      path("api/users/", include("users.api.urls")),
      path("api/products/", include("products.api.urls")),
      path("api/presupuestos/", include("presupuestos.api.urls")),
      path("api/scraping/", include("scraping.api.urls")),
      path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
  ]
  ```

3) **Integración MercadoPago** (endpoint mínimo)
- Crear archivo `products/api/payments.py`:
  ```python
  import mercadopago
  from django.conf import settings
  from rest_framework.decorators import api_view, permission_classes
  from rest_framework.permissions import IsAuthenticatedOrReadOnly
  from rest_framework.response import Response

  @api_view(["POST"])
  @permission_classes([IsAuthenticatedOrReadOnly])
  def crear_preferencia(request):
      sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)
      data = request.data or {}
      item = {
          "title": data.get("title", "Producto"),
          "quantity": int(data.get("quantity", 1)),
          "currency_id": "ARS",
          "unit_price": float(data.get("unit_price", 1000.0)),
      }
      pref = {"items": [item]}
      result = sdk.preference().create(pref)
      return Response(result["response"])
  ```

- En `products/api/urls.py` agregá la ruta:
  ```python
  from django.urls import path
  from rest_framework.routers import DefaultRouter
  from .views import ProductViewSet
  from .payments import crear_preferencia

  router = DefaultRouter()
  router.register(r"", ProductViewSet)  # /api/products/

  urlpatterns = router.urls + [
      path("pago/", crear_preferencia, name="mp-crea-preferencia"),
  ]
  ```

4) **PDF de presupuestos + Telegram** (ya hay base)
- En `presupuestos/api/views.py` ya se crea el Presupuesto y se invoca a `enviar_a_telegram(...)`.
- Confirmá que en `settings.py` estén las variables `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`.
- Si querés generar PDF, podés crear una vista de descarga con `reportlab` o `xhtml2pdf`.
  Ejemplo rápido con reportlab en `presupuestos/views.py`:
  ```python
  from reportlab.pdfgen import canvas
  from django.http import HttpResponse

  def presupuesto_pdf(request, pk):
      response = HttpResponse(content_type="application/pdf")
      response["Content-Disposition"] = f'attachment; filename="presupuesto_{pk}.pdf"'
      p = canvas.Canvas(response)
      p.drawString(100, 800, "Presupuesto Mercadito")
      p.drawString(100, 780, f"ID: {pk}")
      p.showPage()
      p.save()
      return response
  ```

5) **Chat (REST básico)**
- Ya existe `chat` con modelos y vistas. Validá que las rutas estén expuestas (si no, añadí `path("api/chat/", include("chat.urls"))`).

6) **Comparador de precios**
- `scraping/utils.py` ya tiene funciones (`comparar_precios`) simuladas/BS4.
- Asegurate de instalar: `beautifulsoup4`, `requests`, `requests-html`, `lxml_html_clean`, `selenium`, `webdriver-manager` si usás dinámica.

---
## 🚀 Cómo subir esto a un repo limpio

```bash
cd mercadito_mvp
python -m venv venv
source venv/Scripts/activate  # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt

# inicializar repo
git init
git add .
git commit -m "Mercadito MVP limpio"
git branch -M main
git remote add origin <URL_DE_TU_REPO>
git push -u origin main
```

---
## 🧪 Pruebas rápidas después de arrancar

- `python manage.py migrate`
- `python manage.py runserver`
- Abrí:
  - `http://127.0.0.1:8000/` (home)
  - `http://127.0.0.1:8000/swagger/` (documentación API)
  - `POST http://127.0.0.1:8000/api/products/pago/` con JSON:
    ```json
    {"title":"Prueba","quantity":1,"unit_price":1500}
    ```

---
## 🔐 Variables sensibles (.env sugerido)

Crea un `.env` (y no lo subas) con:
```env
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
MERCADOPAGO_ACCESS_TOKEN=
```
y cargalo con `python-dotenv` (opcional) o asignalos en `settings.py` en desarrollo.

---
## 🧠 Defensa ante el profe (explicación simple)
- **Clientes y Productos** via API (DRF).
- **Comparador**: endpoint que usa scraping/BS4 para obtener precios o simulación controlada.
- **Pagos**: endpoint que crea preferencias de MercadoPago.
- **Chat**: REST para mensajes (en grupo/local). En producción lo migraría a WebSockets (Channels).
- **PDF & Telegram**: al crear presupuestos, guardo y envío notificación al canal/usuario.
- **Seguridad**: sesión de 30 min + middleware de autologout.
- **DevOps**: Dockerfile + deploy en servicios tipo Render/PythonAnywhere.