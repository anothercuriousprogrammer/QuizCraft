import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';

import { QuizService } from '../../services/quiz.service';
import { SessionService } from '../../services/session.service';
import { QuizRulesService } from '../../services/quiz-rules.service';

import { PlayableQuiz, QuizAttemptResponse } from '../../models/quiz';

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatRadioModule } from '@angular/material/radio';

/**
 * Manages the quiz-taking interface.
 *
 * Loads the selected quiz, tracks the player's answer selections
 * and coordinates the submission of the completed quiz.
 *
 * Quiz validation is delegated to QuizRulesService, while
 * QuizService handles communication with the backend.
 */
@Component({
  selector: 'app-take-quiz',
  imports: [MatCardModule, MatButtonModule, MatRadioModule],
  templateUrl: './take-quiz.html',
  styleUrl: './take-quiz.css'
})
export class TakeQuiz implements OnInit {

  /** Provides access to the quiz ID in the current route. */
  private readonly route = inject(ActivatedRoute);

  private readonly router = inject(Router);
  private readonly quizService = inject(QuizService);
  private readonly sessionService = inject(SessionService);
  private readonly quizRulesService = inject(QuizRulesService);


  /** Stores the quiz retrieved from the backend. */
  quiz = signal<PlayableQuiz | null>(null);

  /** Stores the ID of the quiz currently being played. */
  quizId = signal<string | null>(null);

  /** Indicates whether a quiz submission is in progress. */
  isSubmitting = signal(false);

  /** Stores an error message related to quiz submission. */
  submissionError = signal('');

  /** Stores the result returned after a successful submission. */
  submissionResult = signal<QuizAttemptResponse | null>(null);

  /** Indicates whether the quiz is being retrieved from the backend. */
  isLoading = signal(true);

  /** Stores an error message if the quiz cannot be loaded. */
  errorMessage = signal('');

  /**
   * Tracks the player's selected answer for each question.
   *
   * Each array position corresponds to a question at the same index.
   * A string represents the selected answer, while null indicates
   * that no answer has been selected.
   */
  selectedAnswers = signal<(string | null)[]>([]);


  /**
   * Loads the quiz identified by the ID in the current route.
   *
   * After successfully retrieving the quiz, initializes an empty
   * answer selection for each question.
   */
  ngOnInit(): void {

    // Retrieve the quiz ID from the route parameter.
    const quizId = this.route.snapshot.paramMap.get('quizId');

    if (!quizId) {
      this.errorMessage.set('No quiz ID was provided.');
      this.isLoading.set(false);
      return;
    }

    this.quizId.set(quizId);

    // Retrieve the quiz through QuizService.
    this.quizService.getQuizById(quizId).subscribe({

      next: (quizData) => {
        this.quiz.set(quizData);

        // Create one empty answer selection for each question.
        this.selectedAnswers.set(
          quizData.questions.map(() => null)
        );

        this.isLoading.set(false);
      },

      error: (error) => {
        this.errorMessage.set(
          error.status === 404
            ? 'Quiz not found.'
            : 'Something went wrong while loading the quiz.'
        );

        this.isLoading.set(false);
      }
    });
  }


  /**
   * Updates the selected answer for a specific question.
   *
   * Creates a new answer array instead of modifying the existing
   * signal value directly.
   *
   * @param questionIndex - The zero-based index of the question.
   * @param answer - The answer selected by the player.
   */
  selectAnswer(questionIndex: number, answer: string): void {

    const updatedAnswers = [...this.selectedAnswers()];

    updatedAnswers[questionIndex] = answer;

    this.selectedAnswers.set(updatedAnswers);
  }


  /**
   * Validates and submits the player's answers to the backend.
   *
   * Prevents duplicate submissions, checks that the required
   * session and quiz information is available, and delegates
   * answer validation to QuizRulesService.
   *
   * On success, stores the result returned by the backend in submissionResult variable.
   * On failure, displays an appropriate error message.
   */
  submitAnswers(): void {

    // Prevent another submission after the quiz has been completed.
    if (this.submissionResult() || this.isSubmitting()) {
      return;
    }

    const quizId = this.quizId();
    const userSessionId = this.sessionService.sessionId();

    // Ensure the required identifiers are available.
    if (!quizId || !userSessionId) {
      this.submissionError.set(
        'Your session or quiz information is missing. Please return to the start.'
      );
      return;
    }

    const answers = this.selectedAnswers();

    // Delegate answer validation to QuizRulesService.
    if (!this.quizRulesService.validateAnswers(answers)) {
      this.submissionError.set(
        'Please answer all questions before submitting.'
      );
      return;
    }

    // Convert the validated answers into a string array.
    const completedAnswers = answers.filter(
      (answer): answer is string => answer !== null
    );

    this.submissionError.set('');
    this.isSubmitting.set(true);

    // Submit the completed quiz attempt through QuizService.
    this.quizService.submitQuiz(
      quizId,
      userSessionId,
      completedAnswers
    ).subscribe({

      next: (result) => {
        this.submissionResult.set(result);
        this.isSubmitting.set(false);
      },

      error: (error) => {
        this.submissionError.set(
          error.error?.error ||
          'Something went wrong while submitting the quiz.'
        );
        this.isSubmitting.set(false);
      }
    });
  }


  /** Navigates the player back to the main dashboard. */
  goToDashboard(): void {
    this.router.navigate(['/dashboard']);
  }
}
