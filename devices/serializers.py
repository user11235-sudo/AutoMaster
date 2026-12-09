#smarthome/devices/serializers.py
from .models import Device

from rest_framework import serializers

class DeviceSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Device
        fields = ['name', 'quantity', 'location']

class SensorReadingSerializer(serializers.Serializer):

    value = serializers.FloatField(
        required=True
    )

    unit = serializers.CharField(
        required=False,
        max_length=20
    )
