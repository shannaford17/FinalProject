from django.db import models

# Create your models here.
class Car(models.Model):
    vin = models.CharField(primary_key=True, max_length=100)

    def __str__(self):
        return self.vin


class Client(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    address_line_1 = models.CharField(max_length=100)
    address_line_2 = models.CharField(max_length=100, null=True)
    phone = models.CharField(max_length=100)

