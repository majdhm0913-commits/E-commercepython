from __future__ import annotations

import random

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from products.models import Category, Product, Review, Recommendation, StockMovement, CartItem, OrderItem


class Command(BaseCommand):
    help = "Remplace le catalogue par des produits artisanaux marocains (ORM uniquement)."

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("Début: remplacement du catalogue (produits artisanaux marocains)."))

        categories_data = [
            "Poterie",
            "Tapis",
            "Bijoux",
            "Cuir",
            "Bois",
            "Textile",
        ]

        # (name, description, price_mad, category_name, stock_min, stock_max)
        products_data = [
            (
                "Tapis berbère fait main (2m x 3m)",
                "Tapis berbère tissé à la main, motifs traditionnels. Idéal salon ou chambre.",
                1200,
                "Tapis",
                3,
                15,
            ),
            (
                "Tapis Beni Ouarain (1.6m x 2.3m)",
                "Laine naturelle, toucher doux, style minimaliste. Pièce artisanale.",
                1750,
                "Tapis",
                2,
                10,
            ),
            (
                "Sac en cuir artisanal",
                "Sac en cuir véritable, cousu main. Bandoulière réglable, finition soignée.",
                350,
                "Cuir",
                5,
                30,
            ),
            (
                "Porte-monnaie en cuir",
                "Porte-monnaie compact en cuir, fait main. Pratique et durable.",
                120,
                "Cuir",
                10,
                60,
            ),
            (
                "Vase en poterie traditionnelle",
                "Vase décoratif en poterie, style marocain. Peint à la main.",
                150,
                "Poterie",
                8,
                40,
            ),
            (
                "Tajine en terre cuite (diamètre 30cm)",
                "Tajine en terre cuite adapté à la cuisson lente. Fabrication artisanale.",
                180,
                "Poterie",
                6,
                35,
            ),
            (
                "Assiette zellige artisanale",
                "Assiette décorative inspirée du zellige, motifs traditionnels.",
                95,
                "Poterie",
                10,
                50,
            ),
            (
                "Bracelet en argent berbère",
                "Bracelet en argent au style berbère, finition martelée.",
                200,
                "Bijoux",
                5,
                25,
            ),
            (
                "Bague en argent avec pierre",
                "Bague artisanale en argent, pierre semi-précieuse. Taille ajustable.",
                160,
                "Bijoux",
                6,
                30,
            ),
            (
                "Collier amulette traditionnel",
                "Collier avec pendentif amulette, style traditionnel marocain.",
                140,
                "Bijoux",
                6,
                30,
            ),
            (
                "Table en bois sculpté",
                "Table basse en bois sculpté, travail artisanal. Pièce décorative et pratique.",
                1800,
                "Bois",
                1,
                6,
            ),
            (
                "Plateau en bois gravé",
                "Plateau en bois gravé, idéal pour service du thé. Fait main.",
                220,
                "Bois",
                4,
                20,
            ),
            (
                "Boîte à bijoux en bois",
                "Boîte à bijoux artisanale en bois, finition vernie, rangement intérieur.",
                260,
                "Bois",
                3,
                18,
            ),
            (
                "Djellaba artisanale",
                "Djellaba confortable en textile traditionnel, couture artisanale.",
                400,
                "Textile",
                4,
                25,
            ),
            (
                "Foulard tissé (écharpe)",
                "Foulard tissé à la main, doux et chaud. Couleurs traditionnelles.",
                180,
                "Textile",
                6,
                35,
            ),
        ]

        with transaction.atomic():
            # Nettoyage simple pour garder la base cohérente (pas d'objets liés à des produits supprimés).
            Review.objects.all().delete()
            Recommendation.objects.all().delete()
            StockMovement.objects.all().delete()
            CartItem.objects.all().delete()
            OrderItem.objects.all().delete()

            deleted_products, _ = Product.objects.all().delete()
            deleted_categories, _ = Category.objects.all().delete()

            self.stdout.write(f"Nettoyage: {deleted_products} produits supprimés, {deleted_categories} catégories supprimées.")

            self.stdout.write("\n--- Création des catégories ---")
            categories_by_name: dict[str, Category] = {}
            for name in categories_data:
                category = Category.objects.create(name=name, slug=slugify(name))
                categories_by_name[name] = category
                self.stdout.write(self.style.SUCCESS(f"✓ {name}"))

            self.stdout.write(f"\n--- Création de {len(products_data)} produits ---")
            created_count = 0
            for name, description, price_mad, category_name, stock_min, stock_max in products_data:
                category = categories_by_name[category_name]
                stock = random.randint(stock_min, stock_max)

                Product.objects.create(
                    name=name,
                    descriptions=description,
                    price=price_mad,
                    category=category,
                    stock=stock,
                )
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"✓ {name} — {price_mad} MAD — stock {stock}"))

        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("Terminé: catalogue artisanat marocain prêt."))
        self.stdout.write(f"Catégories: {Category.objects.count()} | Produits: {Product.objects.count()}")
        self.stdout.write("=" * 60)

