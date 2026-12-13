from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import Car, Client
from django.template import loader


# Create your views here.
def home(request):
    cars = Car.objects.all()
    car = Car.objects.get(id=1)
    cars_attributes = {
        field.name: getattr(car, field.name) for field in car._meta.concrete_fields
    }
    context = {
        'cars_attributes': cars_attributes,
        'cars': cars
    }
    return render(request, "home.html", context)



def cars(request):
    data = list(Car.objects.values('vin'))
    print(data)
    return JsonResponse(data, safe=False)

def create_cars(request):
    data = request.POST
    print(data)
    vin = data.get('vin')

    Car.objects.create(
        vin=vin,
    )

    return redirect('/')

def delete_car(request, vin):
    car = get_object_or_404(Car, vin=vin)
    car.delete()
    return redirect('/')

def update_car(request, vin):
    car = get_object_or_404(Car, vin=vin)
    data = request.POST
    car_vin = data.get('vin')

    car.vin = car_vin
    car.save()
    return redirect('/')

def clients(request):
    if request.method == 'POST':
        data = request.POST
        print(data)
        
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        email = data.get('email')
        address_line_1 = data.get('address_line_1')
        address_line_2 = data.get('address_line_2')
        phone = data.get('phone')

        Client.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            address_line_1=address_line_1,
            address_line_2=address_line_2,
            phone=phone,
        )

        return redirect(request.path)

    return render(request, 'clients.html')