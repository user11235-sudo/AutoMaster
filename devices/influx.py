from django.conf import settings

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

import re
import json


def get_influx_client():
    """
    Создание подключения к InfluxDB.
    """

    required_settings = {
        "INFLUXDB_URL": settings.INFLUXDB_URL,
        "INFLUXDB_ORG": settings.INFLUXDB_ORG,
        "INFLUXDB_BUCKET": settings.INFLUXDB_BUCKET,
        "INFLUXDB_TOKEN": settings.INFLUXDB_TOKEN,
    }

    missing = [
        name for name, value in required_settings.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            f"Не заданы настройки InfluxDB: {', '.join(missing)}"
        )

    return InfluxDBClient(
        url=settings.INFLUXDB_URL,
        token=settings.INFLUXDB_TOKEN,
        org=settings.INFLUXDB_ORG
    )


def write_sensor_data(device, value, unit=None):
    """
    Запись показаний устройства в InfluxDB.
    """

    point = (
        Point("sensor_data")
        .tag("device_id", str(device.pk))
        .tag("device_name", str(device.name))
        .tag("location", str(device.location))
        .field("value", float(value))
    )

    if unit:
        point = point.tag("unit", str(unit))

    client = get_influx_client()

    try:
        write_api = client.write_api(
            write_options=SYNCHRONOUS
        )

        try:
            write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=point
            )
        finally:
            write_api.close()

    finally:
        client.close()

    return True


def read_sensor_data(device_id, start="-30d"):
    """
    Получение показаний устройства из InfluxDB.
    """

    if not re.fullmatch(r"-\d+[smhdw]", start):
        raise ValueError("Некорректный период выборки.")

    flux_query = f'''
    from(bucket: {json.dumps(settings.INFLUXDB_BUCKET)})
        |> range(start: {start})
        |> filter(fn: (r) =>
            r["_measurement"] == "sensor_data"
        )
        |> filter(fn: (r) =>
            r["device_id"] == {json.dumps(str(device_id))}
        )
        |> filter(fn: (r) =>
            r["_field"] == "value"
        )
        |> sort(columns: ["_time"], desc: true)
        |> limit(n: 100)
    '''

    client = get_influx_client()

    try:
        query_api = client.query_api()

        tables = query_api.query(
            query=flux_query,
            org=settings.INFLUXDB_ORG
        )

        results = []

        for table in tables:
            for record in table.records:
                results.append({
                    "time": record.get_time().isoformat(),
                    "device_id": record.values.get("device_id"),
                    "device_name": record.values.get("device_name"),
                    "location": record.values.get("location"),
                    "value": record.get_value(),
                    "unit": record.values.get("unit"),
                })

        return results

    finally:
        client.close()