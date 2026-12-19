from django.db import models

# Create your models here.
class Car(models.Model):
    vin = models.CharField(primary_key=True, max_length=100)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()

    def __str__(self):
        return str(self.vin)


class Client(models.Model):    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    address_line_1 = models.CharField(max_length=100)
    address_line_2 = models.CharField(max_length=100, null=True)
    phone = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)


    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class ServicePackage(models.Model):
    package_id = models.BigAutoField(primary_key=True)
    package_name = models.CharField(max_length=100)

    def __str__(self):
        return self.package_name

class Service(models.Model):
    service_id = models.BigAutoField(primary_key=True)
    service_name = models.CharField(max_length=100)
    est_labor_cost = models.FloatField()
    service_type = models.CharField(max_length=100)
    time = models.FloatField()

    def __str__(self):
        return self.service_name

class Appointment(models.Model):
    appointment_id = models.BigAutoField(primary_key=True)
    client_id = models.ForeignKey(Client, on_delete=models.PROTECT)
    vin = models.ForeignKey("CustomerCars", on_delete=models.PROTECT)
    package_id = models.ForeignKey(ServicePackage, on_delete=models.PROTECT)
    datetime_start = models.DateTimeField()
    datetime_end = models.DateTimeField()
    datetime_dropoff = models.DateTimeField(null=True, blank=True)
    datetime_pickup = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Appointment {self.appointment_id}"

class Owns(models.Model):
    client_id = models.ForeignKey(Client, on_delete=models.CASCADE)
    vin = models.ForeignKey(Car, on_delete=models.CASCADE)

class Sale(models.Model):
    client_id = models.ForeignKey(Client, null=True, on_delete=models.SET_NULL)
    vin = models.ForeignKey("CustomerCars", null=True, on_delete=models.SET_NULL)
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
    vin = models.ForeignKey(Car, primary_key=True, on_delete=models.CASCADE)
    original_price = models.FloatField()

    def __str__(self):
        return f"{self.vin} {self.vin.year} {self.vin.make} {self.vin.model}"

class CustomerCars(models.Model):
    vin = models.OneToOneField(Car, primary_key=True, on_delete=models.CASCADE)
    license_plate = models.CharField(max_length=100)
    state = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.vin.year} {self.vin.make} {self.vin.model} ({self.license_plate})"

class AdditionallyScheduled(models.Model):
    appointment_id = models.ForeignKey(Appointment, null=True, on_delete=models.SET_NULL)
    service_id = models.ForeignKey(Service, null=True, on_delete=models.SET_NULL)

class WasPerformed(models.Model):
    service_id = models.ForeignKey(Service, null=True, on_delete=models.SET_NULL)
    appointment_id = models.ForeignKey(Appointment, null=True, on_delete=models.SET_NULL)
    labor_cost = models.FloatField()
    time = models.FloatField()
    test_result = models.CharField(max_length=10, choices=[('Pass', 'Pass'), ('Fail', 'Fail')], null=True, blank=True)

class PartUsed(models.Model):
    performed_id = models.ForeignKey(WasPerformed, on_delete=models.CASCADE)
    part_id = models.ForeignKey(Part, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

class FailureRequires(models.Model):
    test_id = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='test')
    part_replacement_id = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='reaplcement')
