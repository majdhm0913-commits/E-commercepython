from django.conf import settings
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=250,unique=True)
    slug = models.SlugField(max_length=250,unique=True)
    def __str__(self):
        return self.name
class Product(models.Model):    
    name=models.CharField(max_length=250,unique=True)
    descriptions=models.TextField()
    price=models.DecimalField(max_digits=10,decimal_places=2)
    category=models.ForeignKey(Category,on_delete=models.SET_NULL,null=True,related_name='products')
    stock=models.PositiveIntegerField(default=0)
    seuil_alerte=models.PositiveIntegerField(default=5, help_text="Seuil d'alerte de stock minimum")
    image=models.ImageField(null=True,upload_to='products/')
    def __str__(self):
        return self.name
class Orders(models.Model):
    STATUS_CHOICES = [
        ('en_attente', 'En attente'),
        ('payee', 'Payée'),
    ]
    
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='en_attente')
    created_at = models.DateTimeField(auto_now_add=True)
    shipping_address = models.CharField(max_length=250)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    
    def __str__(self):
        return f"Commande #{self.id} - {self.get_status_display()}"
class OrderItem(models.Model):
    quantity=models.PositiveIntegerField(default=0)
    price=models.DecimalField(max_digits=10,decimal_places=2) 
    product=models.ForeignKey(Product,on_delete=models.SET_NULL,null=True)   
    order=models.ForeignKey(Orders,on_delete=models.SET_NULL,null=True,related_name='items')
    def __str__(self):
        return self.product.name
class Cart(models.Model): 
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.id   
class CartItem(models.Model):
    quantity=models.PositiveIntegerField(default=0)
    product=models.ForeignKey(Product,on_delete=models.SET_NULL,null=True)
    cart=models.ForeignKey(Cart,on_delete=models.SET_NULL,null=True,related_name='items')  
    def __str__(self):
        return self.product.name

class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    
    order = models.OneToOneField(Orders, on_delete=models.CASCADE, related_name='payment')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment {self.id} - {self.statut}"

class Review(models.Model):
    RATING_CHOICES = [
        (1, '1 étoile'),
        (2, '2 étoiles'),
        (3, '3 étoiles'),
        (4, '4 étoiles'),
        (5, '5 étoiles'),
    ]
    
    user = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review {self.id} - {self.product.name} ({self.rating} étoiles)"

class Recommendation(models.Model):
    user = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='recommendations')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='recommendations')
    score = models.FloatField(help_text="Score de recommandation entre 0 et 1")
    reason = models.CharField(max_length=200, help_text="Raison de la recommandation")
    
    def __str__(self):
        return f"Recommendation {self.id} - {self.product.name} pour {self.user.username}"

class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('in', 'Entrée de stock'),
        ('out', 'Sortie de stock'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    quantity = models.IntegerField(help_text="Quantité mouvementée")
    type = models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    date = models.DateTimeField(auto_now_add=True)
    note = models.CharField(
        max_length=255,
        blank=True,
        help_text="Ex. numéro de commande, motif de l'ajustement admin",
    )

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"Mouvement {self.id} - {self.product.name} ({self.type}: {self.quantity})"