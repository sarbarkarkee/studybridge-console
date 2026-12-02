"""Django ORM storage for the console prototype."""
from datetime import datetime, timedelta
from pathlib import Path

import django
from django.conf import settings
from django.db import connections, transaction


if not settings.configured:
    settings.configure(
        INSTALLED_APPS=["StudyBridgeData"],
        USE_TZ=False,
        DEFAULT_AUTO_FIELD="django.db.models.AutoField",
        DATABASES={"default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": "data/studybridge.db",
            "OPTIONS": {"transaction_mode": "IMMEDIATE"},
        }},
    )
    django.setup()

from StudyBridgeData.models import Listing, Request, Slot, User


class Store:
    def __init__(self, path="data/studybridge.db"):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.alias = f"studybridge_{id(self)}"
        connections.databases[self.alias] = dict(
            connections.databases["default"], NAME=str(path)
        )
        self.db = connections[self.alias]
        try:
            with self.db.schema_editor() as schema:
                tables = self.db.introspection.table_names()
                for model in (User, Listing, Slot, Request):
                    if model._meta.db_table not in tables:
                        schema.create_model(model)
            self.seed()
        except Exception:
            self.close()
            raise

    def rows(self, model):
        return model.objects.using(self.alias)

    def seed(self):
        with transaction.atomic(using=self.alias):
            if self.rows(User).exists():
                return
            for id, name, role in [
                ("s1", "Alex", "Student"), ("s2", "Jamie", "Student"),
                ("t1", "Taylor", "Tutor"), ("t2", "Morgan", "Tutor"),
            ]:
                self.rows(User).create(id=id, name=name, role=role)
            self.rows(Listing).create(id=1, tutor="t1", subject="Math", price=25,
                duration=60, active=True, description="Practice algebra and solve examples together.")
            self.rows(Listing).create(id=2, tutor="t2", subject="Python", price=20,
                duration=60, active=True, description="Learn loops, functions, and basic Python.")
            day = (datetime.now() + timedelta(days=1)).replace(
                hour=15, minute=0, second=0, microsecond=0)
            for id, listing, start in [(1, 1, day), (2, 1, day + timedelta(hours=2)),
                                       (3, 2, day), (4, 2, day + timedelta(days=1))]:
                self.rows(Slot).create(id=id, listing=listing, start=start.isoformat(),
                    end=(start + timedelta(hours=1)).isoformat())

    def close(self):
        self.db.close()
        del connections[self.alias]
        del connections.databases[self.alias]
