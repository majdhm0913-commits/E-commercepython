from django.core.management.base import BaseCommand
from faker import Faker
from products.models import Category, Product, Orders, OrderItem, Cart, CartItem
import random
from django.db import models

class Command(BaseCommand):
    
    help = 'Génère des données fictives pour les produits et catégories'

    def handle(self, *args, **kwargs):
       
        faker = Faker('fr-FR')  

        self.stdout.write(self.style.SUCCESS('Début de la génération des données...'))
        
        categories = []  
        
        
        category_names = [
            'Électroménager', 'Téléphones'
        ]
        
        self.stdout.write('\n--- Création des catégories ---')
        
        for name in category_names:
           
            category, created = Category.objects.get_or_create(
                name=name,  
                defaults={   
                    'slug': name.lower().replace(' ', '-').replace('é', 'e')
                }
            )
            
            categories.append(category)  
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Catégorie créée: {name}'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Catégorie existante: {name}'))
        
        product_count = 10  
        
        self.stdout.write(f'\n--- Création de {product_count} produits ---')
        
        created_products = 0  
        
        products_data = [
            ('Réfrigérateur Samsung 250L', 'Réfrigérateur double porte avec freezer', 3500, 'Électroménager'),
            ('Machine à laver LG 8kg', 'Machine à laver frontale 8kg', 2800, 'Électroménager'),
            ('Four micro-ondes Whirlpool', 'Four micro-ondes 30L grill', 1200, 'Électroménager'),
            ('Aspirateur Dyson V15', 'Aspirateur sans fil puissant', 4500, 'Électroménager'),
            ('Bouilloire électrique Philips', 'Bouilloire 1.7L stainless steel', 350, 'Électroménager'),
            ('iPhone 15 Pro 256GB', 'Dernier iPhone avec chip A17 Pro', 14500, 'Téléphones'),
            ('Samsung Galaxy S24 Ultra', 'Smartphone Android premium', 12000, 'Téléphones'),
            ('Xiaomi Redmi Note 13', 'Smartphone milieu de gamme', 3200, 'Téléphones'),
            ('OPPO Find X6', 'Téléphone avec charge rapide', 5800, 'Téléphones'),
            ('Huawei P60 Pro', 'Smartphone photo pro', 8900, 'Téléphones'),
        ]
        
        for i in range(min(product_count, len(products_data))):
            product_name, description, price_dh, category_name = products_data[i]
            stock = random.randint(5, 50)  
            category = Category.objects.get(name=category_name)
            product, created = Product.objects.get_or_create(
                name=product_name,  
                defaults={        
                    'descriptions': description,
                    'price': price_dh, 
                    'category': category,
                    'stock': stock,
                }
            )
            
            if created:
                created_products += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Produit {i+1}: {product_name} ({price_dh} DH)'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'Produit existant: {product_name}'
                    )
                )
        self.stdout.write('\n' + '='*50)
        self.stdout.write(
            self.style.SUCCESS(
                f'Génération terminée!\n'
                f'Catégories disponibles: {Category.objects.count()}\n'
                f'Produits créés: {created_products}/{product_count}\n'
                f'Prix moyen: {Product.objects.aggregate(avg_price=models.Avg("price"))["avg_price"]:.2f} DH' if Product.objects.exists() else ' Aucun produit'
            )
        )
        self.stdout.write('='*50)

