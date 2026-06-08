from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.IntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    description = models.TextField(blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    specifications = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    author = models.CharField(max_length=255)
    publisher = models.CharField(max_length=255)
    isbn = models.CharField(max_length=20, unique=True)
    publication_date = models.DateField(null=True, blank=True)


class Electronics(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    brand = models.CharField(max_length=100)
    warranty_months = models.IntegerField(default=0)
    model_number = models.CharField(max_length=100, null=True, blank=True)


class Fashion(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    size = models.CharField(max_length=10)
    color = models.CharField(max_length=50)
    material = models.CharField(max_length=100, null=True, blank=True)


class Furniture(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    material = models.CharField(max_length=100)
    dimensions = models.CharField(max_length=100)
    weight = models.FloatField(default=0)


class Cosmetics(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    brand = models.CharField(max_length=100)
    skin_type = models.CharField(max_length=50)
    volume = models.CharField(max_length=50)


class Groceries(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    expiration_date = models.DateField()
    origin = models.CharField(max_length=100)
    organic = models.BooleanField(default=False)


class Toys(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    age_group = models.CharField(max_length=50)
    material = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)


class Sports(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    sport_type = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)


class Automotive(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    vehicle_type = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    warranty_months = models.IntegerField(default=0)


class Healthcare(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, primary_key=True)
    usage_instructions = models.TextField()
    brand = models.CharField(max_length=100)
    certification = models.CharField(max_length=100, null=True, blank=True)
