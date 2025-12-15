import os
from typing import Any
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import (
    MetaData,
    create_engine,
    Connection,
)
from tomorrow.schema import weather_points_table, locations_table


class Database:
    def __init__(self):
        self.config = {
            "host": os.getenv("PGHOST", "localhost"),
            "port": os.getenv("PGPORT", "5432"),
            "db": os.getenv("PGDATABASE", "tomorrow"),
            "user": os.getenv("PGUSER", "postgres"),
            "pw": os.getenv("PGPASSWORD", "postgres"),
        }
        self.metadata = MetaData()
        self.engine = create_engine(self.engine_url(), echo=False)

    def engine_url(self) -> str:
        cfg = self.config
        return f"postgresql://{cfg['user']}:{cfg['pw']}@{cfg['host']}:{cfg['port']}/{cfg['db']}"

    def get_engine(self) -> Any:
        return self.engine

    def get_locations_table(self, conn: Connection) -> list:
        rows = conn.execute(locations_table.select()).fetchall()
        return [{"id": r.id, "lat": r.lat, "lon": r.lon} for r in rows]

    def bulk_insert_into_weather_table(self, conn, rows: list) -> None:
        if not rows:
            return

        stmt = insert(weather_points_table).values(rows)

        update_cols = {
            c.name: getattr(stmt.excluded, c.name)
            for c in weather_points_table.columns
            if c.name not in ("id", "location_id", "ts", "is_forecast")
        }

        stmt = stmt.on_conflict_do_update(
            index_elements=["location_id", "ts", "is_forecast"],
            set_=update_cols,
        )

        conn.execute(stmt)
