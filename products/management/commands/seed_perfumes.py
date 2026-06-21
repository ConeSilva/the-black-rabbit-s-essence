from django.core.management.base import BaseCommand
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File

from products.models import Product

import os


PERFUMES = [
    # ====================== MASCULINOS ======================

    {
        "nombre": "Emporio Armani Stronger With You",
        "precio": "130000.00",
        "tipo": "dulce",
        "genero": "men",
        "ml": 100,
        "descripcion": "Vainilla cremosa, castañas tostadas y especias. Huele a cita de invierno, suéter oscuro y abrazo calentito; dulce, sexy y abrazable para la noche.",
        "imagen": "swy.png",
    },
    {
        "nombre": "Spicebomb Extreme",
        "precio": "150000.00",
        "tipo": "oriental",
        "genero": "men",
        "ml": 100,
        "descripcion": "Bomba de especias con pimienta, canela, tabaco y vainilla. Cálido, intenso y llamativo, deja estela y saca cumplidos en noches frías.",
        "imagen": "spicebomb.jpg",
    },
    {
        "nombre": "Azzaro Wanted EDT",
        "precio": "110000.00",
        "tipo": "citrico",
        "genero": "men",
        "ml": 100,
        "descripcion": "Limón brillante con cardamomo, jengibre y un fondo dulce amaderado. Fresco pero fiestero, ideal para salidas de día y noche en primavera/verano.",
        "imagen": "azzaro_wanted_edt.png",
    },
    {
        "nombre": "YSL MYSLF",
        "precio": "140000.00",
        "tipo": "amaderado",
        "genero": "men",
        "ml": 100,
        "descripcion": "Mandarina fresca con corazón floral limpio y base de maderas suaves. Huele a limpio caro, moderno y minimalista; perfecto para oficina, facu y citas tranqui.",
        "imagen": "ysl_myslf.png",
    },
    {
        "nombre": "Dior Homme Sport",
        "precio": "130000.00",
        "tipo": "citrico",
        "genero": "men",
        "ml": 100,
        "descripcion": "Limón, bergamota y maderas ambaradas. Deportiva pero elegante, parece un cítrico común pero tiene el toque chic Dior que se nota en piel.",
        "imagen": "dior_homme_sport.png",
    },
    {
        "nombre": "Acqua di Giò Parfum",
        "precio": "150000.00",
        "tipo": "amaderado",
        "genero": "men",
        "ml": 100,
        "descripcion": "El ADN marino cítrico clásico, pero más profundo, con incienso y maderas. Más maduro y serio que el EDT, perfecto para un señorito prolijo pero sensual.",
        "imagen": "acqua_di_gio_parfum.jpg",
    },
    {
        "nombre": "Phantom, Paco Rabanne",
        "precio": "120000.00",
        "tipo": "dulce",
        "genero": "men",
        "ml": 100,
        "descripcion": "Lavanda limpia con limón, vainilla y vibra medio chicle dulce. Futurista y juvenil, perfecto para boliche, previas y salidas informales.",
        "imagen": "phantom_paco_rabanne.png",
    },
    {
        "nombre": "Boos Intense Night EDP",
        "precio": "90000.00",
        "tipo": "amaderado",
        "genero": "men",
        "ml": 100,
        "descripcion": "Violetas oscuras, maderas y almizcle. Huele a camisa negra y salida nocturna más formal, sencillo pero con presencia.",
        "imagen": "boos_intense_night_edp.jpg",
    },
    {
        "nombre": "Acqua di Giò EDT",
        "precio": "125000.00",
        "tipo": "citrico",
        "genero": "men",
        "ml": 100,
        "descripcion": "Cítricos, notas marinas y fondo limpio. Clásico olor a chico recién bañado, ultra versátil para todos los días y el calor.",
        "imagen": "acqua_di_gio_edt.png",
    },
    {
        "nombre": "Dior Sauvage Parfum",
        "precio": "170000.00",
        "tipo": "oriental",
        "genero": "men",
        "ml": 100,
        "descripcion": "Versión más oscura y ambarada del Sauvage: menos metálico, más denso, con vainilla y resinas. Muy masivo pero más adulto y nocturno.",
        "imagen": "dior_sauvage_parfum.png",
    },
    {
        "nombre": "Jean Paul Gaultier Le Beau Paradise Garden",
        "precio": "140000.00",
        "tipo": "dulce",
        "genero": "men",
        "ml": 100,
        "descripcion": "Coco cremoso, tonka y maderas tropicales. Olor a cuerpo bronceado con perfume sexy: dulce, tropical y bien playero-romántico.",
        "imagen": "jean_paul_gaultier_paradise_garden.png",
    },

    # ====================== FEMENINOS ======================

    {
        "nombre": "Giorgio Armani Sì Eau de Parfum",
        "precio": "170000.00",
        "tipo": "dulce",
        "genero": "women",
        "ml": 100,
        "descripcion": "Vainilla cremosa, grosella negra y flores. Elegante y femenina, vibra de mujer segura que dice que sí a todo lo bueno. Ideal citas y eventos.",
        "imagen": "armani_si_edp.png",
    },
    {
        "nombre": "YSL Libre EDP",
        "precio": "170000.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 100,
        "descripcion": "Lavanda francesa con flor de azahar, jazmín y vainilla. Mezcla de colonia limpia masculina con sensualidad femenina; poderosa y reconocible.",
        "imagen": "ysl_libre_edp.png",
    },
    {
        "nombre": "Lancôme La Vie Est Belle",
        "precio": "160000.00",
        "tipo": "dulce",
        "genero": "women",
        "ml": 100,
        "descripcion": "Iris, praliné, vainilla y patchouli. Postre fino en frasco: mega dulce, femenino y ultra cumplidos. Perfume de sonrisa y vestido.",
        "imagen": "lancome_la_vie_est_belle.jpeg",
    },
    {
        "nombre": "Carolina Herrera Good Girl EDP",
        "precio": "160000.00",
        "tipo": "dulce",
        "genero": "women",
        "ml": 80,
        "descripcion": "Tacón icónico. Jazmín, tuberosa y tonka achocolatada. Juega a la buena y mala: muy sensual, nocturno y perfecto para salir a matar.",
        "imagen": "carolina_herrera_good_girl_edp.png",
    },
    {
        "nombre": "Viktor & Rolf Flowerbomb",
        "precio": "180000.00",
        "tipo": "dulce",
        "genero": "women",
        "ml": 100,
        "descripcion": "Explosión de flores con vainilla y patchouli dulce. Envolvente, femenino y con mucha estela; fragancia de entrada dramática.",
        "imagen": "viktor_y_rolf_flowerbomb.png",
    },
    {
        "nombre": "Rabanne Olympea EDP",
        "precio": "140000.00",
        "tipo": "oriental",
        "genero": "women",
        "ml": 100,
        "descripcion": "Vainilla salada, jazmín acuático y mandarina. Huele a diosa griega moderna: dulce-salada, sexy y adictiva.",
        "imagen": "rabanne_olympea_edp.png",
    },
    {
        "nombre": "Dior Miss Dior EDP",
        "precio": "180000.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 100,
        "descripcion": "Bouquet de rosas, peonía e iris con fondo de vainilla y maderas suaves. Romántica y elegante, vibra de vestido floreado caro.",
        "imagen": "dior_miss_dior_edp.png",
    },
    {
        "nombre": "Armani My Way EDP",
        "precio": "160000.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 100,
        "descripcion": "Azahar, bergamota, tuberosa y jazmín con vainilla. Huele a chica limpia, luminosa y viajera; súper versátil todo el año.",
        "imagen": "armani_my_way_edp.jpeg",
    },
    {
        "nombre": "Mugler Alien Goddess",
        "precio": "150000.00",
        "tipo": "oriental",
        "genero": "women",
        "ml": 100,
        "descripcion": "Coco, vainilla y jazmín solar. Floral-ámbar luminoso, playero pero sofisticado; destaca sin ser empalagoso.",
        "imagen": "mugler_alien_goddess.png",
    },
    {
        "nombre": "Versace Dylan Blue Pour Femme",
        "precio": "130000.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 100,
        "descripcion": "Frutas jugosas, flores limpias y maderas almizcladas. Chica elegante pero moderna; funciona para oficina y boliche.",
        "imagen": "versace_dylan_blue_pour_femme.png",
    },
    {
        "nombre": "Prada Paradoxe EDP",
        "precio": "170000.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 100,
        "descripcion": "Neroli, flor de azahar, almizcles y vainilla suave. Limpio, cremoso y adictivo, con estética chica Prada cool.",
        "imagen": "prada_paradoxe_edp.png",
    },
    {
        "nombre": "Jean Paul Gaultier La Belle",
        "precio": "150000.00",
        "tipo": "dulce",
        "genero": "women",
        "ml": 100,
        "descripcion": "Pera súper jugosa, vainilla espesa y vetiver suave. Postre de pera con crema, ultra sensual para noches y clima fresco.",
        "imagen": "jean_paul_gaultier_la_belle.png",
    },
    {
        "nombre": "Águas de Jabuticaba - Natura",
        "precio": "32100.00",
        "tipo": "floral",
        "genero": "women",
        "ml": 150,
        "descripcion": "Sentí la liviandad y la energía revitalizante de la jabuticaba • combinación de notas florales y de cedro con un toque de poleo • ingredientes de la biodiversidad brasileña • experiencia sensorial de un frutal liviano • energía revitalizante • salida: jabuticaba, bergamota, manzana • corazón: muguet, jazmín, canela • fondo: almizcle, cedro.",
        "imagen": "aguas_jabuticaba.jpg",
    },
    


    # ====================== UNISEX ======================
{
        "nombre": "Santal 33",
        "precio": "350000.00",
        "tipo": "amaderado",
        "genero": "unisex",
        "ml": 100,
        "descripcion": "Una mezcla de sándalo, cuero y cardamomo. Un aroma cremoso, ahumado y moderno que evoca el desierto americano y la sofisticación.",
        "imagen": "lelabo_santal33.png"
    },
    {
        "nombre": "CK One",
        "precio": "85000.00",
        "tipo": "citrico",
        "genero": "unisex",
        "ml": 100,
        "descripcion": "Té verde, bergamota y almizcle. Un perfume fresco, limpio y ligero que definió los 90. Es ultra versátil para cualquier clima.",
        "imagen": "ck_one.png"
    },
    {
        "nombre": "Baccarat Rouge 540",
        "precio": "420000.00",
        "tipo": "oriental",
        "genero": "unisex",
        "ml": 70,
        "descripcion": "Azafrán, ámbar gris y cedro. Un aroma dulce, mineral y resinoso con una estela (proyección) enorme. Opulento y muy elegante.",
        "imagen": "mfk_baccarat540.png"
    }    
]



class Command(BaseCommand):
    help = "Crea perfumes iniciales con imágenes desde media/seed_perfumes/"

    def add_arguments(self, parser):
        parser.add_argument(
            "--owner-username",
            type=str,
            default=None,
            help="Usuario dueño de los productos (vendedor). Opcional.",
        )

    def handle(self, *args, **options):
        owner_username = options.get("owner_username")
        owner = None

        if owner_username:
            User = get_user_model()
            try:
                owner = User.objects.get(username=owner_username)
            except User.DoesNotExist:
                self.stderr.write(
                    self.style.ERROR(f"El usuario '{owner_username}' no existe.")
                )
                return

        # Carpeta donde pusiste las imágenes
        media_seed_dir = os.path.join(settings.BASE_DIR, "media", "seed_perfumes")

        if not os.path.isdir(media_seed_dir):
            self.stderr.write(
                self.style.ERROR(f"No existe la carpeta {media_seed_dir}.")
            )
            return

        for data in PERFUMES:
            nombre = data["nombre"]

            # Evitar duplicados si ya corriste el comando antes
            if Product.objects.filter(nombre=nombre).exists():
                self.stdout.write(
                    self.style.WARNING(f"El producto '{nombre}' ya existe, lo salto.")
                )
                continue

            producto = Product(
                nombre=nombre,
                descripcion=data.get("descripcion", ""),
                precio=data["precio"],
                tipo=data.get("tipo", "") or "",
                genero=data.get("genero", "unisex"),
                ml=data.get("ml"),
            )

            if owner:
                producto.usuario = owner

            imagen_nombre = data.get("imagen")
            if imagen_nombre:
                image_path = os.path.join(media_seed_dir, imagen_nombre)
                if os.path.exists(image_path):
                    with open(image_path, "rb") as f:
                        # se guardará en MEDIA_ROOT/upload_to (ej: media/products/)
                        producto.imagen.save(imagen_nombre, File(f), save=False)
                else:
                    self.stderr.write(
                        self.style.WARNING(
                            f"No encontré la imagen {image_path} para '{nombre}'"
                        )
                    )

            producto.save()
            self.stdout.write(
                self.style.SUCCESS(f"Creado perfume: {nombre}")
            )

        self.stdout.write(self.style.SUCCESS("Seed de perfumes completado ✅"))
