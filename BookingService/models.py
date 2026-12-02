"""The booking names match the earlier class diagram."""
from datetime import datetime
from django.db import transaction
from django.db.models import Q
from StudyBridgeData.store import Listing, Request, Slot, User


class BookingError(ValueError):
    """An expected problem that the console can explain to the user."""


class TutorListing:
    def __init__(self, store, listing):
        self.store = store
        self.id = listing

    def getDetails(self):
        row = self.store.rows(Listing).filter(id=self.id).values().first()
        tutor = self.store.rows(User).filter(id=row["tutor"]).first() if row else None
        if tutor is None:
            raise BookingError("That listing does not exist.")
        return dict(row, name=tutor.name)

    def isActive(self):
        return bool(self.getDetails()["active"])

    def getSlots(self):
        return list(self.store.rows(Slot).filter(
            listing=self.id, start__gt=datetime.now().isoformat()
        ).order_by("start").values())


class TimeSlot:
    def __init__(self, store, slot):
        self.store = store
        self.id = slot

    def getDetails(self):
        row = self.store.rows(Slot).filter(id=self.id).values().first()
        listing = self.store.rows(Listing).filter(id=row["listing"]).first() if row else None
        if listing is None:
            raise BookingError("That time slot does not exist.")
        return dict(row, tutor=listing.tutor, active=listing.active)

    def checkAvailability(self, studentId):
        slot = self.getDetails()
        if not slot["active"] or datetime.fromisoformat(slot["start"]) <= datetime.now():
            return False
        conflicts = self.store.rows(Request).filter(
            Q(student=studentId) | Q(tutor=slot["tutor"]),
            status="Confirmed", start__lt=slot["end"], end__gt=slot["start"],
        )
        return not conflicts.exists()


class BookingRequest:
    def __init__(self, store, student, slot):
        self.store = store
        self.student = student
        self.slot = slot

    def validateGoal(self, goal):
        return bool(goal.strip())

    def submit(self, goal, price):
        if not self.validateGoal(goal):
            raise BookingError("Please enter a learning goal before sending the request.")
        with transaction.atomic(using=self.store.alias):
            if not self.store.rows(User).filter(id=self.student, role="Student").exists():
                raise BookingError("Choose a student account before requesting tutoring.")
            slot = TimeSlot(self.store, self.slot)
            time = slot.getDetails()
            listing = TutorListing(self.store, time["listing"]).getDetails()
            if self.student == time["tutor"]:
                raise BookingError("You cannot request your own listing.")
            if not slot.checkAvailability(self.student):
                raise BookingError("That time is unavailable. Please choose another time.")
            if price != listing["price"]:
                raise BookingError("The price changed. Open the listing again to review it.")
            request, created = self.store.rows(Request).get_or_create(
                student=self.student, slot=self.slot, status="Pending",
                defaults={
                    "tutor": time["tutor"], "subject": listing["subject"],
                    "start": time["start"], "end": time["end"], "price": price,
                    "duration": listing["duration"], "goal": goal.strip(),
                },
            )
            return request.id, created
