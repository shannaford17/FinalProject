from django.test import TestCase
from django.urls import reverse
from .models import Car

# Create your tests here.
class Tests(TestCase):
    def test_create_car(self):
        car = Car.objects.create(vin=103)
        self.assertEqual(car.vin, 103)

    def test_delete_car(self):
        car = Car.objects.create(vin=-1)
        car.delete()
        with self.assertRaises(Car.DoesNotExist):
            Car.objects.get(vin=-1)

    def test_update_car(self):
        car = Car.objects.create(vin=-1)
        car.vin = -10
        car.save()
        updated = Car.objects.get(vin=car.vin)
        self.assertEqual(int(updated.vin), int(car.vin))