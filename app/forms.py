from django import forms
from app.models import Appointment, Service, Owns, PartOfPackage, WasPerformed, PartUsed, Part, Sale, Client, Inventory, CustomerCars


class AppointmentForm(forms.ModelForm):
    additional_services = forms.ModelMultipleChoiceField(queryset=Service.objects.all(), required=False, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Appointment
        fields = ['client_id', 'vin', 'package_id', 'datetime_start', 'datetime_end']
        labels = {
            'client_id': 'Customer',
            'vin': 'Vehicle',
            'package_id': 'Service Package',
            'datetime_start': 'Start Date and Time',
            'datetime_end': 'End Date and Time',
        }
        widgets = {
            'datetime_start': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'datetime_end': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['client_id'].empty_label = '- Select a customer -'
        self.fields['vin'].empty_label = '- Select a vehicle -'
        self.fields['vin'].queryset = CustomerCars.objects.none()
        self.fields['vin'].error_messages['invalid_choice'] = 'The selected customer does not own this vehicle.'

        if self.is_bound:
            try:
                client_id = int(self.data.get(self.add_prefix('client_id')))

                owned_vehicles = Owns.objects.filter(client_id=client_id).values_list('vin_id', flat=True)

                self.fields['vin'].queryset = CustomerCars.objects.filter(pk__in=owned_vehicles)

            except (ValueError, TypeError, OverflowError):
                pass

    def clean(self):
        cleaned_data = super().clean()

        client = cleaned_data.get('client_id')
        vin = cleaned_data.get('vin')
        package = cleaned_data.get('package_id')
        start = cleaned_data.get('datetime_start')
        end = cleaned_data.get('datetime_end')
        additional_services = cleaned_data.get('additional_services')

        if client and vin:
            if not Owns.objects.filter(client_id=client, vin=vin.vin).exists():
                self.add_error('vin', 'The selected customer does not own this vehicle.')

        if start and end:
            if end <= start:
                self.add_error('datetime_end', 'The end time must be after the start time.')

        if package and start and end and end > start:
            package_services = Service.objects.filter(partofpackage__package_id=package)

            if additional_services is not None:
                if package_services.filter(pk__in=additional_services.values_list('pk', flat=True)).exists():
                    self.add_error('additional_services', 'An additional service cannot already be included in the selected package.')

            estimated_time = sum(service.time for service in package_services)

            if additional_services is not None:
                estimated_time += sum(service.time for service in additional_services)

            scheduled_time = (end - start).total_seconds() / 3600

            if scheduled_time < estimated_time:
                self.add_error('datetime_end', f'At least {estimated_time:g} hours must be scheduled for the selected services.')

        return cleaned_data
class ServicePerformedForm(forms.ModelForm):
    class Meta:
        model = WasPerformed
        fields = ['service_id', 'labor_cost', 'time', 'test_result']
        labels = {
            'service_id': 'Service',
            'labor_cost': 'Actual Labor Cost ($)',
            'time': 'Actual Time (Hours)',
            'test_result': 'Test Result'
        }
        widgets = {
            'labor_cost': forms.NumberInput(attrs={'min': 0, 'step': '0.01'}),
            'time': forms.NumberInput(attrs={'min': 0.01, 'step': '0.01'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service_id'].required = True
        self.fields['service_id'].empty_label = '- Select an option -'
        self.fields['test_result'].required = False
        self.fields['test_result'].choices = [('', '- Not Applicable -'), ('Pass', 'Pass'), ('Fail', 'Fail')]

    def clean_labor_cost(self):
        labor_cost = self.cleaned_data['labor_cost']

        if labor_cost < 0:
            raise forms.ValidationError('Labor cost cannot be negative.')

        return labor_cost

    def clean_time(self):
        time = self.cleaned_data['time']

        if time <= 0:
            raise forms.ValidationError('Actual service time must be greater than zero.')

        return time
    
    def clean(self):
        cleaned_data = super().clean()
        service = cleaned_data.get('service_id')
        test_result = cleaned_data.get('test_result')

        if service:
            if service.service_type == 'Test' and not test_result:
                self.add_error('test_result', 'A test result is required for diagnostic tests.')

            elif service.service_type != 'Test' and test_result:
                self.add_error('test_result', 'Test results only apply to diagnostic tests.')

        return cleaned_data
    
class PartUsedForm(forms.ModelForm):
    class Meta:
        model = PartUsed
        fields = ['part_id', 'quantity', 'unit_price']
        labels = {
            'part_id': 'Part',
            'quantity': 'Quantity',
            'unit_price': 'Unit Price ($)'
        }
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 1, 'step': 1}),
            'unit_price': forms.NumberInput(attrs={'min': 0, 'step': '0.01'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['part_id'].required = True
        self.fields['part_id'].empty_label = '- Select an option -'

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']

        if quantity <= 0:
            raise forms.ValidationError('Quantity must be greater than zero.')

        return quantity

    def clean_unit_price(self):
        unit_price = self.cleaned_data['unit_price']

        if unit_price < 0:
            raise forms.ValidationError('Unit price cannot be negative.')

        return unit_price


class SaleForm(forms.ModelForm):

    class Meta:
        model = Sale
        fields = ['client_id', 'sale_price']
        labels = {
            'client_id': 'Client',            
            'sale_price': 'Sale Price',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)        
        self.fields['client_id'].empty_label = '- Select a client -' 
        for field in self.fields.values():
            field.widget.attrs['placeholder'] = field.label

class CustomerCarsForm(forms.ModelForm):

    inventory = forms.ModelChoiceField(
        queryset=Inventory.objects.all(),
        empty_label='- Select a car -'
    )
    
    class Meta:
        model = CustomerCars
        fields = ['license_plate', 'state']
        labels = {
            'license_plate': 'License Plate',
            'state': 'State'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)        
        for field in self.fields.values():
            field.widget.attrs['placeholder'] = field.label

class StatsDashboardForm(forms.Form):
    start_date = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    end_date = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')

        if start and end and end < start:
            self.add_error('End date must be after start date.')

        return cleaned_data