from django.db import models

# Create your models here.
class Car(models.Model):
    vin = models.CharField(primary_key=True, max_length=100)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()

    def __str__(self):
        return self.vin


class Client(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    address_line_1 = models.CharField(max_length=100)
    address_line_2 = models.CharField(max_length=100, null=True)
    phone = models.CharField(max_length=100)

class ServicePackage(models.Model):
    package_id = models.BigAutoField(primary_key=True)
    package_name = models.CharField(max_length=100)

class Service(models.Model):
    service_id = models.BigAutoField(primary_key=True)
    est_labor_cost = models.FloatField()
    service_type = models.CharField(max_length=100)
    time = models.FloatField()

class Appointment(models.Model):
    appointment_id = models.BigAutoField(primary_key=True)
    vin = models.ForeignKey(Car, null=True, on_delete=models.SET_NULL)
    package_id = models.ForeignKey(ServicePackage, null=True, on_delete=models.SET_NULL)
    datetime_dropoff = models.DateTimeField()
    datetime_pickup = models.DateTimeField()

class Owns(models.Model):
    client_id = models.ForeignKey(Client, on_delete=models.CASCADE)
    vin = models.ForeignKey(Car, on_delete=models.CASCADE)

class Sale(models.Model):
    client_id = models.ForeignKey(Client, null=True, on_delete=models.SET_NULL)
    vin = models.ForeignKey(Car, null=True, on_delete=models.SET_NULL)
    sale_price = models.FloatField()
    date = models.DateField()

class PartOfPackage(models.Model):
    service_id = models.ForeignKey(Service, on_delete=models.CASCADE)
    package_id = models.ForeignKey(ServicePackage, on_delete=models.CASCADE)

# consider remapping this sincethe dealership might sell parts they don't replace
class Part(models.Model):
    part_id = models.BigAutoField(primary_key=True)
    service_id = models.ForeignKey(Service, null=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    cost = models.FloatField()

class Inventory(models.Model):
    vin = models.ForeignKey(Car, on_delete=models.CASCADE)
    original_price = models.FloatField()

class CustomerCars(models.Model):
    vin = models.ForeignKey(Car, on_delete=models.CASCADE)
    license_plate = models.CharField(max_length=100)
    state = models.CharField(max_length=100)

class AdditionallyScheduled(models.Model):
    appointment_id = models.ForeignKey(Appointment, null=True, on_delete=models.SET_NULL)
    service_id = models.ForeignKey(Service, null=True, on_delete=models.SET_NULL)

class WasPerformed(models.Model):
    service_id = models.ForeignKey(Service, null=True, on_delete=models.SET_NULL)
    appointment_id = models.ForeignKey(Appointment, null=True, on_delete=models.SET_NULL)
    labor_cost = models.FloatField()
    time = models.FloatField()

class FailureRequires(models.Model):
    test_id = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='test')
    part_replacement_id = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='reaplcement')
