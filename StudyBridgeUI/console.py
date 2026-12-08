"""Simple input and output for the core booking use case."""
from datetime import datetime
from AccountService.models import Student, Tutor
from BookingService.models import BookingError, BookingRequest, TutorListing
from StudyBridgeData.store import Store


def show_requests(rows):
    if not rows:
        print("No requests yet.")
    for row in rows:
        print(f"Request {row['id']} | {row['subject']} | {row['start'].replace('T', ' ')} "
              f"| ${row['price']} | {row['status']} | Goal: {row['goal']}")


def read_date(label):
    text = input(label).strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text).isoformat()
    except ValueError:
        raise BookingError("Use a date and time like 2026-12-05 15:00.")


def request_session(store, student):
    subject = input("Subject (Math or Python, or leave blank): ").strip()
    text = input("Maximum price in USD (whole number, or leave blank): ").strip()
    try:
        price = int(text) if text else None
    except ValueError:
        raise BookingError("Enter a whole number for the price.")
    if price is not None and price < 0:
        raise BookingError("The maximum price cannot be negative.")
    start = read_date("Earliest time (YYYY-MM-DD HH:MM, or leave blank): ")
    end = read_date("Latest time (YYYY-MM-DD HH:MM, or leave blank): ")
    if start and end and end <= start:
        raise BookingError("The latest time must be after the earliest time.")
    rows = student.searchTutors(subject, price, start, end)
    if not rows:
        print("No tutors match those filters. Try another subject, price, or time.")
        return
    print("\nMATCHING TUTORS")
    for row in rows:
        print(f"{row['id']}. {row['name']} | {row['subject']} | ${row['price']}")
    try:
        choice = int(input("Listing number: "))
    except ValueError:
        raise BookingError("Enter a listing number from the list.")
    if choice not in [row["id"] for row in rows]:
        raise BookingError("Choose one of the matching listings.")
    listing = TutorListing(store, choice)
    row = listing.getDetails()
    print(f"\n{row['name']} | {row['subject']} | ${row['price']} | {row['duration']} minutes")
    print(row["description"])
    slots = [time for time in listing.getSlots()
             if (not start or time["start"] >= start) and (not end or time["end"] <= end)]
    for time in slots:
        print(f"Slot {time['id']}: {time['start'].replace('T', ' ')} to {time['end'].replace('T', ' ')}")
    try:
        slot = int(input("Slot number: "))
    except ValueError:
        raise BookingError("Enter a slot number from the list.")
    if slot not in [time["id"] for time in slots]:
        raise BookingError("Choose a slot from this listing.")
    goal = input("What do you want to learn? ")
    request = BookingRequest(store, student.id, slot)
    if not request.validateGoal(goal):
        raise BookingError("Please enter a learning goal before sending the request.")
    time = next(time for time in slots if time["id"] == slot)
    print(f"\nREVIEW: {row['subject']} | {time['start'].replace('T', ' ')} "
          f"| {row['duration']} minutes | ${row['price']}")
    print("Goal:", goal.strip())
    print("Payment is arranged outside StudyBridge. No payment is taken here.")
    if input("Send this request? (y/n): ").strip().lower() != "y":
        print("Cancelled. No request was created.")
        return
    id, created = request.submit(goal, row["price"])
    if created:
        print(f"SUCCESS: Request {id} is Pending. The tutor still needs to accept it.")
    else:
        print(f"Request {id} is already Pending. No duplicate was created.")
    print("\nSTUDENT DASHBOARD")
    show_requests(student.getDashboard())
    print("\nTUTOR REQUEST LIST")
    show_requests(Tutor(store, row["tutor"]).getRequests())


def review_requests(store):
    tutor_id = input("Tutor ID (t1 or t2): ").strip()
    if tutor_id not in ("t1", "t2"):
        raise BookingError("Choose t1 or t2.")
    tutor = Tutor(store, tutor_id)
    pending = [row for row in tutor.getRequests() if row["status"] == "Pending"]
    show_requests(pending)
    if not pending:
        return
    choice = input("Request number (Enter to go back): ").strip()
    if not choice:
        return
    try:
        request_id = int(choice)
    except ValueError:
        raise BookingError("Enter a request number from the list.")
    action = input("Accept or decline? (a/d): ").strip().lower()
    if action not in ("a", "d"):
        raise BookingError("Enter a to accept or d to decline.")
    status = tutor.decideRequest(request_id, action == "a")
    print(f"Request {request_id} is {status}.")


def run():
    store = Store()
    student = Student(store, "s1")
    print("STUDYBRIDGE | CONSOLE PROTOTYPE")
    print("Demo student: Alex (s1). Demo accounts replace sign in in this prototype.")
    print("Times use this computer's local time. Data is saved in data/studybridge.db.")
    try:
        while True:
            print("\n1. Request a Private Tutoring Session\n2. View student dashboard\n3. View tutor requests\n4. Review a pending request\n0. Exit")
            choice = input("Choose: ").strip()
            try:
                if choice == "1":
                    request_session(store, student)
                elif choice == "2":
                    show_requests(student.getDashboard())
                elif choice == "3":
                    tutor = input("Tutor ID (t1 or t2): ").strip()
                    if tutor not in ("t1", "t2"):
                        raise BookingError("Choose t1 or t2.")
                    show_requests(Tutor(store, tutor).getRequests())
                elif choice == "4":
                    review_requests(store)
                elif choice == "0":
                    break
                else:
                    print("Choose 1, 2, 3, 4, or 0.")
            except BookingError as error:
                print("MESSAGE:", error)
    except (EOFError, KeyboardInterrupt):
        print("\nStudyBridge closed.")
    finally:
        store.close()
