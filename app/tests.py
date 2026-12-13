from django.test import TestCase
from django.urls import reverse
from .models import Client

# Create your tests here.
class Tests(TestCase):


    def test_create_client(self):
        client = Client.objects.create(
            first_name='First',
            last_name='Last',
            email='test@email.com',
            address_line_1='Address Line 1',
            address_line_2='Address Line 2',
            phone='123-456-7890'
        )
        self.assertEqual(client.first_name, 'First')
        self.assertEqual(client.last_name, 'Last')
        self.assertEqual(client.email, 'test@email.com')
        self.assertEqual(client.address_line_1, 'Address Line 1')
        self.assertEqual(client.address_line_2, 'Address Line 2')
        self.assertEqual(client.phone, '123-456-7890')

    def test_blank_address_2(self):
        client = Client.objects.create(
            first_name='First',
            last_name='Last',
            email='test@email.com',
            address_line_1='Address Line 1',
            phone='123-456-7890'
        )
        self.assertEqual(client.first_name, 'First')
        self.assertEqual(client.last_name, 'Last')
        self.assertEqual(client.email, 'test@email.com')
        self.assertEqual(client.address_line_1, 'Address Line 1')
        self.assertIsNone(client.address_line_2)
        self.assertEqual(client.phone, '123-456-7890')