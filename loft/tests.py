from django.test import TestCase

# Create your tests here.
numbers = [2, 4, 6, 8]

if any(n > 10 for n in numbers):
    print("found large number")