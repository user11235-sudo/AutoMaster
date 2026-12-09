from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Device
from .serializers import (
    DeviceSerializer,
    SensorReadingSerializer,
)

from .influx import (
    write_sensor_data,
    read_sensor_data,
)


class DeviceViewSet(viewsets.ModelViewSet):

    queryset = Device.objects.all()

    serializer_class = DeviceSerializer

    @action(
        detail=True,
        methods=["get", "post"],
        url_path="readings"
    )
    def readings(self, request, pk=None):

        device = self.get_object()

        # Запись показаний датчика
        if request.method == "POST":

            serializer = SensorReadingSerializer(
                data=request.data
            )

            serializer.is_valid(raise_exception=True)

            data = serializer.validated_data

            try:
                write_sensor_data(
                    device=device,
                    value=data["value"],
                    unit=data.get("unit")
                )

            except Exception as exc:
                return Response(
                    {
                        "detail": "Ошибка записи данных в InfluxDB.",
                        "error": str(exc)
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            return Response(
                {
                    "detail": "Показания успешно сохранены.",
                    "device_id": device.pk,
                    "value": data["value"],
                    "unit": data.get("unit")
                },
                status=status.HTTP_201_CREATED
            )

        # Получение истории показаний
        start = request.query_params.get(
            "start",
            "-30d"
        )

        try:
            readings = read_sensor_data(
                device_id=device.pk,
                start=start
            )

        except ValueError as exc:
            raise ValidationError({
                "start": str(exc)
            })

        except Exception as exc:
            return Response(
                {
                    "detail": "Ошибка получения данных из InfluxDB.",
                    "error": str(exc)
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        return Response(
            {
                "device_id": device.pk,
                "count": len(readings),
                "results": readings
            }
        )