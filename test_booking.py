import unittest

from AccountService.models import Student, Tutor
from BookingService.models import BookingError, BookingRequest
from StudyBridgeData.store import Store


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.tutor = Tutor(self.store, "t1")

    def book(self, student="s1", slot=1, price=25):
        return BookingRequest(self.store, student, slot).submit("Practice", price)[0]

    def test_accept_updates_student_dashboard(self):
        request_id = self.book()
        self.assertEqual(self.tutor.decideRequest(request_id, True), "Confirmed")
        self.assertEqual(Student(self.store, "s1").getDashboard()[0]["status"], "Confirmed")

    def test_decline(self):
        request_id = self.book()
        self.assertEqual(self.tutor.decideRequest(request_id, False), "Declined")
        self.assertEqual(self.tutor.getRequests()[0]["status"], "Declined")

    def test_other_tutor_cannot_decide(self):
        request_id = self.book()
        with self.assertRaises(BookingError):
            Tutor(self.store, "t2").decideRequest(request_id, True)
        self.assertEqual(self.tutor.getRequests()[0]["status"], "Pending")

    def test_already_decided_request_cannot_change(self):
        request_id = self.book()
        self.tutor.decideRequest(request_id, False)
        with self.assertRaises(BookingError):
            self.tutor.decideRequest(request_id, True)

    def test_accept_declines_only_overlapping_requests(self):
        chosen = self.book()
        same_tutor = self.book(student="s2")
        same_student = self.book(slot=3, price=20)
        later = self.book(slot=2)
        self.tutor.decideRequest(chosen, True)
        t1 = {row["id"]: row["status"] for row in self.tutor.getRequests()}
        t2 = {row["id"]: row["status"] for row in Tutor(self.store, "t2").getRequests()}
        self.assertEqual(t1[same_tutor], "Declined")
        self.assertEqual(t2[same_student], "Declined")
        self.assertEqual(t1[later], "Pending")

    def test_booking_after_confirmation_rejects_overlap(self):
        self.tutor.decideRequest(self.book(), True)
        with self.assertRaises(BookingError):
            self.book(student="s2")
