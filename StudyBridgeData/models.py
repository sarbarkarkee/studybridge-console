from django.db import models


class User(models.Model):
    id = models.TextField(primary_key=True)
    name = models.TextField()
    role = models.TextField()

    class Meta:
        db_table = "users"

class Listing(models.Model):
    tutor = models.TextField()
    subject = models.TextField()
    description = models.TextField()
    price = models.IntegerField()
    duration = models.IntegerField()
    active = models.BooleanField()

    class Meta:
        db_table = "listings"

class Slot(models.Model):
    listing = models.IntegerField()
    start = models.TextField()
    end = models.TextField()

    class Meta:
        db_table = "slots"

class Request(models.Model):
    student = models.TextField()
    tutor = models.TextField()
    slot = models.IntegerField()
    subject = models.TextField()
    start = models.TextField()
    end = models.TextField()
    price = models.IntegerField()
    duration = models.IntegerField()
    goal = models.TextField()
    status = models.TextField()

    class Meta:
        db_table = "requests"
        constraints = [models.UniqueConstraint(
            fields=["student", "slot"], condition=models.Q(status="Pending"),
            name="one_pending_request",
        )]

