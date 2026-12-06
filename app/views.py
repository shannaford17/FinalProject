from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import Car

# Create your views here.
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
