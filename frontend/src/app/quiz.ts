import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

/**
 * Defines the information required to create a new quiz.
 */
export interface CreateQuizRequest {
  title: string;
  description: string;
  user_session_id: string;
}

/**
 * Defines the response returned by Flask after creating a quiz.
 */
export interface CreateQuizResponse {
  quiz_id: string;
  status: string;
}

/**
 * Defines the structure of a quiz question.
 *
 * Contains the question text, one correct answer
 * and one or more incorrect answers.
 */
export interface QuizQuestion {
  question_text: string;
  correct_answer: string;
  incorrect_answers: string[];
}

/**
 * Defines the response returned by Flask after saving quiz questions.
 */
export interface SaveQuestionsResponse {
  quiz_id: string;
  question_count: number;
}

/**
 * Defines the structure of a quiz displayed in the recently created quizzes list.
 *
 * Contains the quiz ID, title, author's username and creation date.
 */
export interface RecentQuiz {
  quiz_id: string;
  title: string;
  author: string;
  created_at: string;
}

/**
 * Defines the response returned by Flask when retrieving recent quizzes.
 *
 * Contains an array of recently published quizzes.
 */
export interface RecentQuizzesResponse {
  quizzes: RecentQuiz[];
}

/**
 * Defines the complete quiz information returned to a player.
 *
 * Contains the quiz details and an array of playable questions.
 * The correct answers are deliberately excluded from this structure.
 */
export interface PlayableQuiz {
  quiz_id: string;
  title: string;
  description: string;
  author: string;
  questions: PlayableQuizQuestion[];
}

/**
 * Defines the structure of a question returned to a player taking a quiz.
 *
 * Contains the question text and an array of answer options.
 * The correct answer is not identified or exposed separately.
 */
export interface PlayableQuizQuestion {
  question_text: string;
  options: string[];
}

/**
 * Defines the response returned by Flask after a player submits a quiz.
 *
 * Contains the attempt ID, achieved score and total number of questions.
 */
export interface QuizAttemptResponse {
  message: string;
  attempt_id: string;
  score: number;
  total_questions: number;
}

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



// ........ //


// END OF INTERFACES // START OF SERVICE CLASS


// ......... //


/**
 * Manages database operations for quizzes.
 * Communicates with the Flask API.
 * Provides methods for:
 *  - Creating a new quiz
 * 
 * 
 */
@Injectable({
  providedIn: 'root'
})
export class QuizService {

  /**
   * Angular HTTP client used to communicate with Flask.
   */
  private http = inject(HttpClient);

  /** Base URL of the Flask quiz API. */
  private readonly quizApiUrl = 'http://127.0.0.1:5001/api/quizzes';

  /**
   * Sends the HTTP request to create a new quiz to the Flask backend.
  *
  * Sends the quiz title, description and creator's session ID
  * to Flask. Returns the response containing the generated quiz ID and status.
  *
  * @param quizData - Information required to create the quiz.
  * @returns An Observable containing the newly created quiz's information.
  */
  createQuiz(quizData: CreateQuizRequest): Observable<CreateQuizResponse> {
    return this.http.post<CreateQuizResponse>(
      this.quizApiUrl,
      quizData
    );
  }

  /**
   * Saves all questions belonging to an existing quiz.
   *
   * Sends the quiz ID and the complete array of questions
   * to Flask in a single HTTP POST request.
   *
   * @param quizId - ID of the quiz to which the questions belong.
   * @param questions - Array containing all questions to be saved.
   * @returns An Observable containing the backend's confirmation response.
   */
  saveQuestions(
    quizId: string,
    questions: QuizQuestion[]
  ): Observable<SaveQuestionsResponse> {

    return this.http.post<SaveQuestionsResponse>(
      `${this.quizApiUrl}/${quizId}/questions`,
      { questions: questions }
    );
  }


  /**
   * Retrieves the five most recently published quizzes.
   *
   * Sends a GET request to the Flask backend.
   *
   * @returns An Observable containing the list of recent quizzes.
   */
  getRecentQuizzes(): Observable<RecentQuizzesResponse> {

    return this.http.get<RecentQuizzesResponse>(
      `${this.quizApiUrl}/recent`
    );
  }

  /**
   * Retrieves a specific published quiz using its ID.
   *
   * Sends a GET request to the Flask backend.
   * Returns the quiz in a format intended for players.
   *
   * @param quizId - ID of the quiz to retrieve.
   * @returns An Observable containing the playable quiz.
   */
  getQuizById(quizId: string): Observable<PlayableQuiz> {
    return this.http.get<PlayableQuiz>(`${this.quizApiUrl}/${quizId}`);
  }

  /**
   * Submits a player's answers for a specific quiz attempt.
   *
   * Sends a POST request to Flask, which evaluates the answers
   * and stores the resulting quiz attempt in MongoDB.
   *
   * @param quizId - ID of the quiz being attempted.
   * @param userSessionId - Session ID identifying the player.
   * @param answers - Array containing the player's submitted answers.
   * @returns An Observable containing the attempt result and achieved score.
   */
  submitQuiz(
    quizId: string,
    userSessionId: string,
    answers: string[]
  ): Observable<QuizAttemptResponse> {
    return this.http.post<QuizAttemptResponse>(
    `${this.quizApiUrl}/${quizId}/attempts`,
    {
      user_session_id: userSessionId,
      answers: answers
    }
  );
  }

  /**
   * Retrieves all available leaderboard entries.
   *
   * Sends a GET request to the Flask leaderboard endpoint.
   *
   * @returns An Observable containing the leaderboard entries.
   */
  getLeaderboards(): Observable<LeaderboardsResponse> {

    return this.http.get<LeaderboardsResponse>(
    `${this.quizApiUrl}/../leaderboards`
    );
  }

}

