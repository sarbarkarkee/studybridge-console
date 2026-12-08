"""Small account classes used by the console."""
from datetime import datetime
from django.db import transaction
from django.db.models import Q
from StudyBridgeData.store import Listing, Request, Slot, User
from BookingService.models import BookingError, TimeSlot


class Student:
    def __init__(self, store, studentId):
        self.store = store
        self.id = studentId

    def searchTutors(self, subject, maxPrice=None, start=None, end=None):
        times = self.store.rows(Slot).filter(start__gt=datetime.now().isoformat())
        if start:
            times = times.filter(start__gte=start)
        if end:
            times = times.filter(end__lte=end)
        listings = self.store.rows(Listing).filter(
            active=True, subject__icontains=subject,
            id__in=times.values("listing"),
        )
        if maxPrice is not None:
            listings = listings.filter(price__lte=maxPrice)
        names = dict(self.store.rows(User).values_list("id", "name"))
        return [dict(row, name=names[row["tutor"]])
                for row in listings.order_by("id").values() if row["tutor"] in names]

    def getDashboard(self):
        requests = self.store.rows(Request).filter(student=self.id).filter(
            Q(status="Pending") | Q(status="Confirmed", start__gt=datetime.now().isoformat())
        )
        return list(requests.order_by("start").values())


class Tutor:
    def __init__(self, store, tutorId):
        self.store = store
        self.id = tutorId

    def getRequests(self):
        return list(self.store.rows(Request).filter(tutor=self.id).order_by("start").values())

    def publishListing(self, subject, price):
        raise NotImplementedError("Adding listings is not built yet. Use the sample listings.")

    def decideRequest(self, request_id, accept):
        with transaction.atomic(using=self.store.alias):
            requests = self.store.rows(Request)
            request = requests.filter(id=request_id, tutor=self.id).first()
            if request is None:
                raise BookingError("That request does not belong to this tutor.")
            if request.status != "Pending":
                raise BookingError("Only pending requests can be changed.")

            if accept and not TimeSlot(self.store, request.slot).checkAvailability(request.student):
                raise BookingError("That time is unavailable. The request is still pending.")

            request.status = "Confirmed" if accept else "Declined"
            request.save(update_fields=["status"])
            if accept:
                requests.filter(
                    Q(student=request.student) | Q(tutor=request.tutor),
                    status="Pending", start__lt=request.end, end__gt=request.start,
                ).update(status="Declined")
            return request.status
