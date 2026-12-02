"""Names kept for the A3 folder plan. These features are not built yet."""
class StudyTask:
    def create(self, title, due):
        raise NotImplementedError("Study tasks are not built yet.")


class SessionSummary:
    def save(self, requestId, text):
        raise NotImplementedError("Session summaries are not built yet.")

    def assignTask(self, title, due):
        raise NotImplementedError("Assigned practice is not built yet.")
