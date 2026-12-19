import os
import django
from django.db import transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from app.models import Car, Client, ServicePackage, Service, Appointment, Owns, Sale, PartOfPackage, Part, Inventory, CustomerCars, AdditionallyScheduled, WasPerformed, FailureRequires, PartUsed

with transaction.atomic():
    # Clear all tables
    print('Clearing all tables...')
    PartUsed.objects.all().delete()
    AdditionallyScheduled.objects.all().delete()
    WasPerformed.objects.all().delete()
    FailureRequires.objects.all().delete()
    PartOfPackage.objects.all().delete()
    Owns.objects.all().delete()
    Appointment.objects.all().delete()
    Sale.objects.all().delete()
    Inventory.objects.all().delete()
    CustomerCars.objects.all().delete()
    Part.objects.all().delete()
    Service.objects.all().delete()
    ServicePackage.objects.all().delete()

    # Core entity tables
    Client.objects.all().delete()
    Car.objects.all().delete()

    print('Done.')

print('Setting up Client table...')
client1 = Client.objects.create(first_name='Alice', last_name='Gallegos', email='alice.gallegos@email.com', address_line_1='12 Penny Lane', address_line_2='', phone='908-555-5837', city='Newark', state='NJ')
client2 = Client.objects.create(first_name='Bob', last_name='Pugh', email='bob.pugh@email.com', address_line_1='58 Electric Avenue', address_line_2='Apt. 10', phone='973-555-1263', city='Newark', state='NJ')
client3 = Client.objects.create(first_name='Carol', last_name='Stephenson', email='carol.stephenson@email.com', address_line_1='221B Baker St.', address_line_2='', phone='201-555-9238', city='Newark', state='NJ')
client4 = Client.objects.create(first_name='Dave', last_name='Zavala', email='dave.zavala@email.com', address_line_1='102 Beale Street', address_line_2='', phone='732-555-6467', city='Newark', state='NJ')
print('Done.')

print('Setting up Car table...')
car1 = Car.objects.create(vin=1, make='Nissan', model='Skyline', year=1999)
car2 = Car.objects.create(vin=2, make='Toyota', model='Supra', year=1994)
car3 = Car.objects.create(vin=3, make='Audi', model='Quattro', year=1980)
car4 = Car.objects.create(vin=4, make='Honda', model='Civic Type R', year=1999)
car5 = Car.objects.create(vin=5, make='Mazda', model='MX-5', year=1997)
car6 = Car.objects.create(vin=6, make='Toyota', model='Camry', year=2025)
car7 = Car.objects.create(vin=7, make='Honda', model='Accord', year=2024)
car8 = Car.objects.create(vin=8, make='Nissan', model='Altima', year=2023)
car9 = Car.objects.create(vin=9, make='Toyota', model='Camry', year=2025)
car10 = Car.objects.create(vin=10, make='Mazda', model='CX-5', year=2026)
print('Done.')

print('Setting up CustomerCars...')
customer_car1 = CustomerCars.objects.create(vin=car1, license_plate='ABC1234', state='NJ')
customer_car2 = CustomerCars.objects.create(vin=car2, license_plate='DEF5678', state='NJ')
customer_car3 = CustomerCars.objects.create(vin=car3, license_plate='GHI9012', state='NY')
customer_car4 = CustomerCars.objects.create(vin=car4, license_plate='JKL3456', state='NJ')
customer_car5 = CustomerCars.objects.create(vin=car5, license_plate='MNO7890', state='PA')
print('Done.')

print('Setting up Inventory...')
inventory1 = Inventory.objects.create(vin=car6, original_price=28500)
inventory2 = Inventory.objects.create(vin=car7, original_price=26000)
inventory3 = Inventory.objects.create(vin=car8, original_price=22500)
inventory4 = Inventory.objects.create(vin=car9, original_price=29000)
inventory5 = Inventory.objects.create(vin=car10, original_price=32000)
print('Done.')

print('Setting up ServicePackage...')
package1 = ServicePackage.objects.create(package_id=1, package_name='1-Year Package')
package2 = ServicePackage.objects.create(package_id=2, package_name='2-Year Package')
package3 = ServicePackage.objects.create(package_id=3, package_name='3-Year Package')
package4 = ServicePackage.objects.create(package_id=4, package_name='4-Year Package')
package5 = ServicePackage.objects.create(package_id=5, package_name='5-Year Package')
print('Done.')

print('Setting up Appointment...')
appointment1 = Appointment.objects.create(appointment_id=1, client_id=client1, vin=customer_car1, package_id=package1, datetime_start='2026-12-01T10:00:00Z', datetime_end='2026-12-01T12:00:00Z', datetime_dropoff='2026-12-01T10:00:00Z', datetime_pickup='2026-12-01T12:30:00Z')
appointment2 = Appointment.objects.create(appointment_id=2, client_id=client1, vin=customer_car1, package_id=package1, datetime_start='2026-12-04T10:00:00Z', datetime_end='2026-12-04T12:00:00Z', datetime_dropoff='2026-12-04T10:00:00Z', datetime_pickup='2026-12-04T12:30:00Z')
appointment3 = Appointment.objects.create(appointment_id=3, client_id=client2, vin=customer_car2, package_id=package1, datetime_start='2026-12-08T10:00:00Z', datetime_end='2026-12-08T12:00:00Z', datetime_dropoff='2026-12-08T10:00:00Z', datetime_pickup='2026-12-08T13:00:00Z')
appointment4 = Appointment.objects.create(appointment_id=4, client_id=client3, vin=customer_car3, package_id=package3, datetime_start='2026-12-14T10:00:00Z', datetime_end='2026-12-14T15:00:00Z', datetime_dropoff='2026-12-14T10:00:00Z', datetime_pickup=None)
appointment5 = Appointment.objects.create(appointment_id=5, client_id=client2, vin=customer_car2, package_id=package2, datetime_start='2026-12-18T11:00:00Z', datetime_end='2026-12-18T14:00:00Z', datetime_dropoff=None, datetime_pickup=None)
print('Done.')

print('Setting up Owns...')
owns1 = Owns.objects.create(client_id=client1, vin=car1)
owns2 = Owns.objects.create(client_id=client2, vin=car2)
owns3 = Owns.objects.create(client_id=client3, vin=car3)
owns4 = Owns.objects.create(client_id=client3, vin=car4)
owns5 = Owns.objects.create(client_id=client4, vin=car5)
print('Done.')

print('Setting up Sale...')
sale1 = Sale.objects.create(client_id=client1, vin=customer_car1, sale_price=80000, date='2023-10-25')
sale2 = Sale.objects.create(client_id=client2, vin=customer_car2, sale_price=90000, date='2024-7-30')
sale3 = Sale.objects.create(client_id=client3, vin=customer_car4, sale_price=75000, date='2021-4-21')
sale4 = Sale.objects.create(client_id=client4, vin=customer_car5, sale_price=12000, date='2019-8-20')
print('Done.')

print('Setting up Service...')
service1 = Service.objects.create(service_id=1, service_name='Engine Diagnostic', est_labor_cost=120, service_type='Test', time=1)
service2 = Service.objects.create(service_id=2, service_name='Brake Inspection', est_labor_cost=50, service_type='Test', time=.5)
service3 = Service.objects.create(service_id=3, service_name='Oil Change', est_labor_cost=40, service_type='PartReplacement', time=.5)
service4 = Service.objects.create(service_id=4, service_name='Spark Plug Replacement', est_labor_cost=100, service_type='PartReplacement', time=1)
service5 = Service.objects.create(service_id=5, service_name='Exhaust System Inspection', est_labor_cost=75, service_type='Test', time=.75)
service6 = Service.objects.create(service_id=6, service_name='Muffler Replacement', est_labor_cost=150, service_type='PartReplacement', time=1.5)
service7 = Service.objects.create(service_id=7, service_name='Headrest Replacement', est_labor_cost=25, service_type='PartReplacement', time=.25)
print('Done.')

print('Setting up Part...')
part1 = Part.objects.create(part_id=1, service_id=service3, name='Oil', cost=20)
part2 = Part.objects.create(part_id=2, service_id=service3, name='Gasket', cost=5)
part3 = Part.objects.create(part_id=3, service_id=service7, name='Headrest', cost=100)
part4 = Part.objects.create(part_id=4, service_id=service6, name='Muffler', cost=300)
part5 = Part.objects.create(part_id=5, service_id=service4, name='Spark Plug', cost=50)
print('Done.')

print('Setting up PartOfPackage...')
PartOfPackage.objects.create(package_id=package1, service_id=service2)
PartOfPackage.objects.create(package_id=package1, service_id=service3)

PartOfPackage.objects.create(package_id=package2, service_id=service1)
PartOfPackage.objects.create(package_id=package2, service_id=service2)
PartOfPackage.objects.create(package_id=package2, service_id=service3)

PartOfPackage.objects.create(package_id=package3, service_id=service1)
PartOfPackage.objects.create(package_id=package3, service_id=service2)
PartOfPackage.objects.create(package_id=package3, service_id=service3)
PartOfPackage.objects.create(package_id=package3, service_id=service4)

PartOfPackage.objects.create(package_id=package4, service_id=service1)
PartOfPackage.objects.create(package_id=package4, service_id=service2)
PartOfPackage.objects.create(package_id=package4, service_id=service3)
PartOfPackage.objects.create(package_id=package4, service_id=service5)

PartOfPackage.objects.create(package_id=package5, service_id=service1)
PartOfPackage.objects.create(package_id=package5, service_id=service2)
PartOfPackage.objects.create(package_id=package5, service_id=service3)
PartOfPackage.objects.create(package_id=package5, service_id=service4)
PartOfPackage.objects.create(package_id=package5, service_id=service5)
print('Done.')

print('Setting up FailureRequires...')
FailureRequires.objects.create(test_id=service1, part_replacement_id=service4)
FailureRequires.objects.create(test_id=service5, part_replacement_id=service6)
print('Done.')

print('Setting up AdditionallyScheduled...')
AdditionallyScheduled.objects.create(appointment_id=appointment1, service_id=service7)
AdditionallyScheduled.objects.create(appointment_id=appointment3, service_id=service5)
AdditionallyScheduled.objects.create(appointment_id=appointment4, service_id=service6)
AdditionallyScheduled.objects.create(appointment_id=appointment5, service_id=service7)
print('Done.')

print('Setting up WasPerformed...')
performed1 = WasPerformed.objects.create(appointment_id=appointment1, service_id=service2, labor_cost=50, time=.5, test_result='Pass')
performed2 = WasPerformed.objects.create(appointment_id=appointment1, service_id=service3, labor_cost=40, time=.5)
performed3 = WasPerformed.objects.create(appointment_id=appointment1, service_id=service7, labor_cost=25, time=.25)

performed4 = WasPerformed.objects.create(appointment_id=appointment2, service_id=service2, labor_cost=50, time=.5, test_result='Pass')
performed5 = WasPerformed.objects.create(appointment_id=appointment2, service_id=service3, labor_cost=45, time=.75)

performed6 = WasPerformed.objects.create(appointment_id=appointment3, service_id=service2, labor_cost=50, time=.5, test_result='Pass')
performed7 = WasPerformed.objects.create(appointment_id=appointment3, service_id=service3, labor_cost=40, time=.5)
performed8 = WasPerformed.objects.create(appointment_id=appointment3, service_id=service5, labor_cost=75, time=.75, test_result='Pass')

performed9 = WasPerformed.objects.create(appointment_id=appointment4, service_id=service1, labor_cost=120, time=1, test_result='Fail')
print('Done.')

print('Setting up PartUsed...')
PartUsed.objects.create(performed_id=performed2, part_id=part1, quantity=1, unit_price='20.00')
PartUsed.objects.create(performed_id=performed2, part_id=part2, quantity=1, unit_price='5.00')
PartUsed.objects.create(performed_id=performed3, part_id=part3, quantity=1, unit_price='100.00')

PartUsed.objects.create(performed_id=performed5, part_id=part1, quantity=1, unit_price='20.00')
PartUsed.objects.create(performed_id=performed5, part_id=part2, quantity=1, unit_price='5.00')

PartUsed.objects.create(performed_id=performed7, part_id=part1, quantity=1, unit_price='20.00')
PartUsed.objects.create(performed_id=performed7, part_id=part2, quantity=1, unit_price='5.00')
print('Done.')