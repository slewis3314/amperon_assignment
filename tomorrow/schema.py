from sqlalchemy import (
    MetaData,
    Table,
    Column,
    Integer,
    Float,
    DateTime,
    Boolean,
    String,
)

weather_points_table = Table(
    "weather_points",
    MetaData(),
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("location_id", Integer, nullable=False),
    Column("ts", DateTime, nullable=False),
    Column("retrieved_at", DateTime, nullable=False),
    Column("is_forecast", Boolean, nullable=False),
    Column("temperature_c", Float),
    Column("wind_speed_m_s", Float),
    Column("humidity_percent", Float),
    Column("precip_mm", Float),
    Column("raw_json", String, nullable=False),
    extend_existing=True,
)


locations_table = Table(
    "locations",
    MetaData(),
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("lat", Float, nullable=False),
    Column("lon", Float, nullable=False),
)
