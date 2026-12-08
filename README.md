StudyBridge is a Python console app for requesting private tutoring. Django saves requests in a local SQLite database.

1. Install Python 3.11 or newer.
2. Download the project from GitHub and open the folder in VS Code.
3. Open the VS Code terminal and run:

```powershell
python -m pip install -r requirements.txt
python main.py
```

If Django is already installed in the project's .venv folder, run `.\.venv\Scripts\python.exe main.py` on Windows.

Choose 1, enter Math and a maximum price of 30, and leave both dates blank. Choose listing 1 and enter one of the slot numbers shown. Enter a learning goal and type y to send the request. It appears as Pending in both views. Try leaving the goal blank to see the error message.

To accept or decline a request, choose 4 and enter the tutor ID. Use t1 for the Math tutor. A confirmed session closes overlapping pending requests for the same student or tutor. Study tasks, sign in, and payments are outside the demo.

Run the booking checks with `python -m unittest test_booking`. The checks use a temporary in-memory database.

- StudyBridgeUI shows the console menu.
- AccountService and BookingService handle searches and bookings.
- StudyBridgeData saves records with Django.
- StudySupportService and AdministrationService hold planned features.
- docs holds the A1 to A3 documents.

I chose the tutoring request as the main feature for StudyBridge and decided to keep it as a simple console program. I used Codex to help write and simplify the Python code and set up Django to save requests. Codex also helped fix a bug where the program checked the student’s schedule but missed conflicts on the tutor’s schedule. The booking flow was tested to make sure requests saved correctly and a blank learning goal showed a clear message.
