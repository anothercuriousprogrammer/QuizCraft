/**
 * Defines one entry in the leaderboard.
 *
 * Contains information about the quiz, its highest score and the user
 * who achieved that score, including the date of achievement.
 */
export interface LeaderboardEntry {
  quiz_id: string;
  quiz_title: string;
  quiz_author: string;
  quiz_created_at: string;
  highest_score: number;
  total_questions: number;
  achieved_by: string;
  achieved_at: string;
}

/**
 * Defines the response returned by Flask when retrieving leaderboards.
 *
 * Contains an array of leaderboard entries.
 */
export interface LeaderboardsResponse {
  leaderboards: LeaderboardEntry[];
}
