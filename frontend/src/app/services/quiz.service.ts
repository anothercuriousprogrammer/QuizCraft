import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import {
  CreateQuizRequest,
  CreateQuizResponse,
  QuizQuestion,
  SaveQuestionsResponse,
  RecentQuizzesResponse,
  PlayableQuiz,
  QuizAttemptResponse
} from '../models/quiz';


/**
 * Handles HTTP communication with the Flask API for quiz operations.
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

}

