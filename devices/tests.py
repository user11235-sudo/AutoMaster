from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from unittest.mock import patch

from .models import Device


class DeviceReadingsTests(APITestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.client.force_authenticate(user=self.user)

        self.device = Device.objects.create(
            name="Тестовый датчик",
            quantity="temperature",
            location="Гараж"
        )

        self.url = reverse(
            "device-readings",
            kwargs={"pk": self.device.pk}
        )

    @patch("devices.views.write_sensor_data")
    def test_create_reading(self, mock_write):

        response = self.client.post(
            self.url,
            {
                "value": 23.5,
                "unit": "°C"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        mock_write.assert_called_once_with(
            device=self.device,
            value=23.5,
            unit="°C"
        )

    @patch("devices.views.read_sensor_data")
    def test_get_readings(self, mock_read):

        mock_read.return_value = [
            {
                "device_id": str(self.device.pk),
                "device_name": self.device.name,
                "location": self.device.location,
                "value": 23.5,
                "unit": "°C",
                "time": "2026-12-09T12:00:00+00:00"
            }
        ]

        response = self.client.get(
            self.url,
            {"start": "-7d"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["count"],
            1
        )

        mock_read.assert_called_once_with(
            device_id=self.device.pk,
            start="-7d"
        )

    @patch("devices.views.write_sensor_data")
    def test_reading_without_value(self, mock_write):

        response = self.client.post(
            self.url,
            {
                "unit": "°C"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        mock_write.assert_not_called()

    @patch("devices.views.read_sensor_data")
    def test_invalid_period(self, mock_read):

        mock_read.side_effect = ValueError(
            "Некорректный период выборки."
        )

        response = self.client.get(
            self.url,
            {"start": "yesterday"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
    @patch("devices.views.read_sensor_data")
    def test_get_readings_default_period(self, mock_read):

        mock_read.return_value = []

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 0)

        mock_read.assert_called_once_with(
            device_id=self.device.pk,
            start="-30d"
        )

    @patch("devices.views.write_sensor_data")
    def test_influx_write_error(self, mock_write):

        mock_write.side_effect = Exception(
            "InfluxDB unavailable"
        )

        response = self.client.post(
            self.url,
            {
                "value": 24.5,
                "unit": "°C"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

        mock_write.assert_called_once()

    @patch("devices.views.read_sensor_data")
    def test_influx_read_error(self, mock_read):

        mock_read.side_effect = Exception(
            "InfluxDB unavailable"
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

        mock_read.assert_called_once()

    @patch("devices.views.read_sensor_data")
    def test_readings_for_nonexistent_device(self, mock_read):

        url = reverse(
            "device-readings",
            kwargs={"pk": 999999}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        mock_read.assert_not_called()