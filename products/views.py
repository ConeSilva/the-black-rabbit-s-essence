from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator

from products.models import Product
from products.forms import ProductForm
from users.roles import es_vendedor, es_admin_local  


def home(request):
    return render(request, "products/home.html")


# ---------- CRUD DE PRODUCTOS ----------

def product_list(request):
    productos_lista = Product.objects.all().order_by("-creado")

    filtro = request.GET.get("filtro")
    tipo = request.GET.get("tipo")
    genero = request.GET.get("genero")

    # Filtro "mis perfumes"
    if filtro == "mios" and request.user.is_authenticated:
        productos_lista = productos_lista.filter(usuario=request.user)

    # Filtro por tipo
    if tipo:
        productos_lista = productos_lista.filter(tipo=tipo)

    # Filtro por género (men / women / unisex)
    if genero in ["men", "women", "unisex"]:
        productos_lista = productos_lista.filter(genero=genero)
    

    # PAGINACIÓN 
    paginator = Paginator(productos_lista, 9)
    page_number = request.GET.get("page")
    productos = paginator.get_page(page_number)

    return render(request, "products/list.html", {
        "productos": productos
    })


@login_required
def product_create(request):
    # Solo vendedor o admin_local pueden crear productos
    if not (es_vendedor(request.user) or es_admin_local(request.user)):
        messages.error(request, "No tenés permisos para publicar productos.")
        return redirect("product-list")

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save(commit=False)
            producto.usuario = request.user
            producto.save()
            messages.success(request, "Producto publicado correctamente.")
            return redirect("product-list")
    else:
        form = ProductForm()

    return render(request, "products/create.html", {"form": form})


@login_required
def product_edit(request, pk):
    producto = get_object_or_404(Product, pk=pk)

    # Admin puede todo. Si no es admin:
    if not es_admin_local(request.user):
        # tiene que ser vendedor Y dueño del producto
        if (not es_vendedor(request.user)) or (producto.usuario != request.user):
            messages.error(request, "No podés editar este producto.")
            return redirect("product-list")

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto actualizado correctamente.")
            return redirect("product-list")
    else:
        form = ProductForm(instance=producto)

    return render(request, "products/edit.html", {"form": form, "producto": producto})


@login_required
def product_delete(request, pk):
    producto = get_object_or_404(Product, pk=pk)

    # Igual lógica que en edit
    if not es_admin_local(request.user):
        if (not es_vendedor(request.user)) or (producto.usuario != request.user):
            messages.error(request, "No podés borrar este producto.")
            return redirect("product-list")

    producto.delete()
    messages.success(request, "Producto eliminado correctamente.")
    return redirect("product-list")


def product_detail(request, pk):
    producto = get_object_or_404(Product, pk=pk)
    return render(request, "products/detail.html", {"producto": producto})