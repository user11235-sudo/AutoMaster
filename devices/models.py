#smarthome/devices/models.py
from django.db import models

class Device(models.Model):
    name = models.CharField(max_length=50)
    quantity = models.CharField(max_length=50)
    location = models.CharField(max_length=50)
