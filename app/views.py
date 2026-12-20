from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import Car, Client, Appointment, AdditionallyScheduled, PartOfPackage, WasPerformed, FailureRequires, Part, PartUsed, CustomerCars, Inventory, Sale, Owns
from django.template import loader
from django.db import transaction
from .forms import AppointmentForm, ServicePerformedForm, PartUsedForm, SaleForm, CustomerCarsForm, StatsDashboardForm
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.http import require_POST
from decimal import Decimal
from datetime import date
from django.db.models import Sum, Count

# Create your views here.
def home(request):
    return redirect('sale')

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

def sale(request):
    if request.method == 'POST':
        sale_form = SaleForm(request.POST, prefix='sale')
        customer_cars_form = CustomerCarsForm(request.POST, prefix='customer_cars')
        if sale_form.is_valid() and customer_cars_form.is_valid():
            # insert car bought from Inventory to CustomerCar
            customer_car = customer_cars_form.save(commit=False)
            car = customer_cars_form.cleaned_data['inventory'].vin
            customer_car.vin = car
            customer_car.save()

            # delete sold car from Inventory
            Inventory.objects.filter(pk=car).delete()

            # insert sale data to Sale
            sale = sale_form.save(commit=False)
            car = CustomerCars.objects.get(pk=car.vin)
            sale.vin = customer_car
            sale_date = date.today().isoformat()
            sale.date = sale_date
            sale.save()

            # create ownership record for the purchased vehicle
            Owns.objects.get_or_create(client_id=sale.client_id, vin=customer_car.vin)

            return redirect('sale_details', vin=sale.vin_id)

    sale_form = SaleForm(prefix='sale')
    customer_cars_form = CustomerCarsForm(prefix='customer_cars')
    context = {
        "sale_form": sale_form,
        "customer_cars_form": customer_cars_form
    }

    return render(request, 'sale.html', context)

def sale_details(request, vin):
    sale = Sale.objects.get(vin_id=vin)
    print(sale)
    
    context = {
        'sale': sale,
    }

    return render(request, 'sale_details.html', context)

def clients(request):
    if request.method == 'POST':
        data = request.POST        
        
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        email = data.get('email')
        address_line_1 = data.get('address_line_1')
        address_line_2 = data.get('address_line_2')
        phone = data.get('phone')
        city = data.get('city')
        state = data.get('state')

        Client.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            address_line_1=address_line_1,
            address_line_2=address_line_2,
            phone=phone,
            city=city,
            state=state
        )

        return redirect('sale')

    return render(request, 'clients.html')

def service(request):
    appointments = Appointment.objects.all().order_by('datetime_start')

    context = {
        'appointments': appointments
    }

    return render(request, 'service.html', context)

def schedule_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                appointment = form.save()

                for service in form.cleaned_data['additional_services']:
                    AdditionallyScheduled.objects.create(appointment_id=appointment, service_id=service)

            return redirect('service')

    else:
        form = AppointmentForm()

    customer_vehicles = {}

    for ownership in Owns.objects.all():
        vehicles = CustomerCars.objects.filter(pk=ownership.vin_id).select_related('vin')

        for vehicle in vehicles:
            customer_vehicles.setdefault(str(ownership.client_id_id), []).append({
                'vin': str(vehicle.pk),
                'label': str(vehicle)
            })

    context = {
        'form': form,
        'customer_vehicles': customer_vehicles
    }

    return render(request, 'schedule.html', context)

def appointment_details(request, appointment_id, invalid_part_form=None, invalid_performed_id=None):
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)
    package_services = PartOfPackage.objects.filter(package_id=appointment.package_id)
    additional_services = AdditionallyScheduled.objects.filter(appointment_id=appointment)
    performed_services = WasPerformed.objects.filter(appointment_id=appointment)

    package_service_ids = package_services.values_list('service_id', flat=True)
    additional_service_ids = additional_services.values_list('service_id', flat=True)
    performed_service_ids = performed_services.values_list('service_id', flat=True)

    available_service_ids = (set(package_service_ids) | set(additional_service_ids)) - set(performed_service_ids)

    form = ServicePerformedForm()
    form.fields['service_id'].queryset = form.fields['service_id'].queryset.filter(pk__in=available_service_ids)

    if request.method == 'POST' and invalid_part_form is None:
        with transaction.atomic():
            appointment = get_object_or_404(Appointment.objects.select_for_update(), appointment_id=appointment_id)

            if appointment.datetime_dropoff is None or appointment.datetime_pickup is not None:
                return redirect('appointment_details', appointment_id=appointment_id)

            form = ServicePerformedForm(request.POST)
            form.fields['service_id'].queryset = form.fields['service_id'].queryset.filter(pk__in=available_service_ids)

            if form.is_valid():
                service = form.cleaned_data['service_id']

                if WasPerformed.objects.filter(appointment_id=appointment, service_id=service).exists():
                    form.add_error('service_id', 'This service has already been performed.')
                else:
                    performed = form.save(commit=False)
                    performed.appointment_id = appointment
                    performed.save()

                    if performed.test_result == 'Fail':
                        required_replacements = FailureRequires.objects.filter(test_id=service)

                        for replacement in required_replacements:
                            replacement_service = replacement.part_replacement_id

                            if not PartOfPackage.objects.filter(package_id=appointment.package_id, service_id=replacement_service).exists():
                                if not WasPerformed.objects.filter(appointment_id=appointment, service_id=replacement_service).exists():
                                    AdditionallyScheduled.objects.get_or_create(appointment_id=appointment, service_id=replacement_service)

                    return redirect('appointment_details', appointment_id=appointment_id)

    parts_used = PartUsed.objects.filter(performed_id__appointment_id=appointment)

    for item in parts_used:
        item.total_cost = item.quantity * item.unit_price

    part_forms = []

    if appointment.datetime_dropoff and not appointment.datetime_pickup:
        for performed in performed_services:
            if performed.service_id and performed.service_id.service_type == 'PartReplacement':
                available_parts = Part.objects.filter(service_id=performed.service_id)

                if available_parts.exists():
                    if invalid_part_form is not None and performed.pk == invalid_performed_id:
                        part_form = invalid_part_form
                    else:
                        part_form = PartUsedForm(auto_id=f'part_{performed.pk}_%s')

                    part_form.fields['part_id'].queryset = available_parts
                    part_form.fields['part_id'].label_from_instance = lambda part: part.name

                    part_forms.append({
                        'performed': performed,
                        'form': part_form
                    })

    context = {
        'appointment': appointment,
        'package_services': package_services,
        'additional_services': additional_services,
        'performed_services': performed_services,
        'form': form,
        'parts_used': parts_used,
        'part_forms': part_forms
    }

    return render(request, 'appointment_details.html', context)

@require_POST
def record_dropoff(request, appointment_id):
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)

    if appointment.datetime_dropoff is None and appointment.datetime_pickup is None:
        appointment.datetime_dropoff = timezone.now()
        appointment.save(update_fields=['datetime_dropoff'])

    return redirect('appointment_details', appointment_id=appointment_id)

@require_POST
def record_part_used(request, appointment_id, performed_id):
    with transaction.atomic():
        appointment = get_object_or_404(Appointment.objects.select_for_update(), appointment_id=appointment_id)
        performed = get_object_or_404(WasPerformed, pk=performed_id, appointment_id=appointment)

        if appointment.datetime_dropoff is None or appointment.datetime_pickup is not None:
            return redirect('appointment_details', appointment_id=appointment_id)

        if not performed.service_id or performed.service_id.service_type != 'PartReplacement':
            return redirect('appointment_details', appointment_id=appointment_id)

        form = PartUsedForm(request.POST, auto_id=f'part_{performed.pk}_%s')
        form.fields['part_id'].queryset = Part.objects.filter(service_id=performed.service_id)
        form.fields['part_id'].label_from_instance = lambda part: part.name

        if form.is_valid():
            part_used = form.save(commit=False)
            part_used.performed_id = performed
            part_used.save()

            return redirect('appointment_details', appointment_id=appointment_id)

    return appointment_details(request, appointment_id, invalid_part_form=form, invalid_performed_id=performed_id)

@require_POST
def record_pickup(request, appointment_id):
    with transaction.atomic():
        appointment = get_object_or_404(Appointment.objects.select_for_update(), appointment_id=appointment_id)

        if appointment.datetime_dropoff is None or appointment.datetime_pickup is not None:
            return redirect('appointment_details', appointment_id=appointment_id)

        package_service_ids = PartOfPackage.objects.filter(package_id=appointment.package_id).values_list('service_id', flat=True)
        additional_service_ids = AdditionallyScheduled.objects.filter(appointment_id=appointment).values_list('service_id', flat=True)
        performed_services = WasPerformed.objects.filter(appointment_id=appointment)
        performed_service_ids = performed_services.values_list('service_id', flat=True)

        required_service_ids = set(package_service_ids) | set(additional_service_ids)

        if not required_service_ids.issubset(set(performed_service_ids)):
            messages.error(request, 'All scheduled services must be performed before vehicle pickup.')
            return redirect('appointment_details', appointment_id=appointment_id)

        for performed in performed_services:
            if performed.service_id and performed.service_id.service_type == 'PartReplacement':
                if not PartUsed.objects.filter(performed_id=performed).exists():
                    messages.error(request, 'All replacement services must have their parts recorded before vehicle pickup.')
                    return redirect('appointment_details', appointment_id=appointment_id)

        appointment.datetime_pickup = timezone.now()
        appointment.save(update_fields=['datetime_pickup'])

    return redirect('appointment_details', appointment_id=appointment_id)

def service_bill(request, appointment_id):
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)

    if appointment.datetime_pickup is None:
        return redirect('appointment_details', appointment_id=appointment_id)

    performed_services = WasPerformed.objects.filter(appointment_id=appointment)
    parts_used = PartUsed.objects.filter(performed_id__appointment_id=appointment)

    total_labor_cost = Decimal('0.00')
    total_parts_cost = Decimal('0.00')
    total_labor_time = 0

    for item in performed_services:
        total_labor_cost += Decimal(str(item.labor_cost)).quantize(Decimal('0.01'))
        total_labor_time += item.time

    for item in parts_used:
        item.total_cost = item.quantity * item.unit_price
        total_parts_cost += item.total_cost

    total_cost = total_labor_cost + total_parts_cost

    service_duration = appointment.datetime_pickup - appointment.datetime_dropoff
    duration_hours = service_duration.total_seconds() / 3600

    context = {
        'appointment': appointment,
        'performed_services': performed_services,
        'parts_used': parts_used,
        'total_labor_cost': total_labor_cost,
        'total_parts_cost': total_parts_cost,
        'total_labor_time': total_labor_time,
        'total_cost': total_cost,
        'duration_hours': duration_hours
    }

    return render(request, 'service_bill.html', context)


def stats_dashboard(request):
    
    if request.method == 'POST':
        form = StatsDashboardForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            sales = Sale.objects.all().filter(date__range=(str(data['start_date']), str(data['end_date'])))

    else:
        form = StatsDashboardForm()
        sales = Sale.objects.all()

    salesPerType = sales.values('vin__vin__make','vin__vin__model', 'vin__vin__year').annotate(
        num_sold=Count('vin__vin'),
        total_sales=Sum('sale_price')
    )
    
    context = {
        'form': form,
        'sales': sales,
        'numSales': sales.count(),
        'salesPerType': salesPerType,
    }

    return render(request, 'stats_dashboard.html', context)
