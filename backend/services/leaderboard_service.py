
from datetime import timezone
from repositories.leaderboard_repository import LeaderboardRepository


class LeaderboardService:
    """
    Handles the application logic related to quiz leaderboards.

    Decides whether a new leaderboard entry should be created
    or an existing entry should be updated.
    """

    def __init__(self, leaderboard_repository: LeaderboardRepository):
        """
        Initializes the service with the leaderboard repository.

        Args:
            leaderboard_repository: Handles leaderboard database operations.
        """
        self.leaderboard_repository = leaderboard_repository

    def update_leaderboard(self, quiz, user_session, score, achieved_at):
        """
        Creates or updates the leaderboard entry after a quiz attempt.

        A leaderboard entry is updated when:
        - The new score is higher than the existing highest score.
        - The score is equal, but the new achievement date is earlier.

        Args:
            quiz: The quiz document from MongoDB.
            user_session: The player's session document from MongoDB.
            score: The score achieved in the attempt.
            achieved_at: The completion date and time of the attempt.
        """

        # Prepare the information to be stored in the leaderboard.
        leaderboard_entry = {
            "quiz_id": quiz["_id"],
            "quiz_title": quiz["title"],
            "quiz_author": quiz["author"],
            "quiz_created_at": quiz["created_at"],
            "highest_score": score,
            "total_questions": len(quiz["questions"]),
            "achieved_by": user_session["username"],
            "achieved_at": achieved_at
        }

        # Check whether this quiz already has a leaderboard entry.
        existing_entry = self.leaderboard_repository.find_by_quiz_id(
            quiz["_id"]
        )

        # If this is the first completed attempt, create an entry.
        if existing_entry is None:
            self.leaderboard_repository.create_entry(leaderboard_entry)
            return

        # Retrieve the date when the existing best score was achieved.
        existing_achieved_at = existing_entry["achieved_at"]

        # MongoDB may return dates without timezone information.
        # Interpret such dates as UTC to make the comparison safe.
        if existing_achieved_at.tzinfo is None:
            existing_achieved_at = existing_achieved_at.replace(
                tzinfo=timezone.utc
            )

        # Update the entry if the new score is higher,
        # or if the score is equal and the new attempt was earlier.
        if (
            score > existing_entry["highest_score"]
            or (
                score == existing_entry["highest_score"]
                and achieved_at < existing_achieved_at
            )
        ):
            self.leaderboard_repository.update_entry(
                existing_entry["_id"],
                leaderboard_entry
            )

    def get_leaderboards(self):
        """
        Retrieves and formats all leaderboard entries.

        Returns:
            A dictionary containing the leaderboard entries.
        """

        # Retrieve all leaderboard entries, newest quizzes first.
        leaderboard_entries = (
            self.leaderboard_repository.find_all_sorted()
        )

        # Prepare a list that can be converted into JSON.
        leaderboard_list = []

        # Go through each leaderboard document.
        for entry in leaderboard_entries:

            # Add the relevant information to the response list.
            leaderboard_list.append({
                "quiz_id": str(entry["quiz_id"]),
                "quiz_title": entry["quiz_title"],
                "quiz_author": entry["quiz_author"],
                "quiz_created_at": entry["quiz_created_at"].isoformat(),
                "highest_score": entry["highest_score"],
                "total_questions": entry["total_questions"],
                "achieved_by": entry["achieved_by"],
                "achieved_at": entry["achieved_at"].isoformat()
            })

        # Return the response expected by Angular.
        return {
            "leaderboards": leaderboard_list
        }
