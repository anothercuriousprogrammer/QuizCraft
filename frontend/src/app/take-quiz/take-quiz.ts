import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { QuizService, PlayableQuiz, QuizAttemptResponse } from '../quiz';
import { SessionService } from '../session';

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatRadioModule } from '@angular/material/radio';

/**
 * Displays a quiz that the user can take.
 *
 * Retrieves the quiz information from the Flask backend,
 * allows the player to select answers and submits those answers
 * for evaluation.
 *
 * After submission, the component stores and displays the result
 * returned by the backend.
 *
 * Implements OnInit to automatically retrieve the quiz
 * when the component is initialized.
 */
@Component({
  selector: 'app-take-quiz',
  imports: [ MatCardModule, MatButtonModule, MatRadioModule ],
  templateUrl: './take-quiz.html',
  styleUrl: './take-quiz.css'
})
export class TakeQuiz implements OnInit {

  /**
   * Angular service used to retrieve information from the current URL.
   * Used to access the quiz ID passed as a route parameter.
   */
  private route = inject(ActivatedRoute);

  
  private router = inject(Router);
  private quizService = inject(QuizService);
  private sessionService = inject(SessionService);

  /** Stores the quiz information retrieved from the Flask backend. */
  quiz = signal<PlayableQuiz | null>(null);

  /** Stores the ID of the quiz currently being played. */
  quizId = signal<string | null>(null);

  /** Indicates whether the quiz submission is currently being processed. */
  isSubmitting = signal(false);

  /** Stores an error message if submitting the quiz fails or required information is missing. */
  submissionError = signal('');

  /** Stores the result returned by Flask after the quiz is submitted. */
  submissionResult = signal<QuizAttemptResponse | null>(null);

  /**
   * Indicates whether the quiz information is currently being retrieved.
   * Initially set to true because the quiz has not yet been loaded.
   */
  isLoading = signal(true);

  /** Stores an error message if the quiz cannot be retrieved from the Flask backend. */
  errorMessage = signal('');

  /**
   * Stores the answer selected by the player for each question.
   *
   * Each array position corresponds to the question at the same index.
   * A string represents the selected answer, while null means
   * that the player has not selected an answer yet.
   *
   * Initially contains an empty array.
   */
  selectedAnswers = signal<(string | null)[]>([]);

  /**
   * Angular lifecycle hook called when the component is initialized.
   *
   * Retrieves the quiz ID from the current URL and requests
   * the corresponding quiz information from the Flask backend.
   *
   * If the quiz is successfully retrieved, its information is stored
   * and an empty answer selection is created for every question.
   *
   * If the quiz cannot be retrieved, an appropriate error message
   * is stored and the loading state is deactivated.
   */
  ngOnInit(): void {

    // Retrieve the quiz ID from the URL parameter named 'quizId'.
    // Example: /take-quiz/65abc123...
    const quizId = this.route.snapshot.paramMap.get('quizId');

    // Stop if the URL does not contain a quiz ID.
    if (!quizId) {
      this.errorMessage.set('No quiz ID was provided.');
      this.isLoading.set(false);
      return;
    }

    // Store the quiz ID in the quizId signal for later use.
    this.quizId.set(quizId);

    // Request the quiz information from the Flask backend through QuizService.
    this.quizService.getQuizById(quizId).subscribe({

      // Executes when the backend successfully returns the quiz.
      next: (quizData) => {

        // Store the received quiz information in the quiz signal.
        this.quiz.set(quizData);

        // Create an empty answer selection for every question.
        this.selectedAnswers.set(
          quizData.questions.map(() => null)
        );

        // Deactivate the loading indicator because the quiz has loaded.
        this.isLoading.set(false);
      },

      // Executes if the HTTP request fails.
      error: (error) => {

        if (error.status === 404) {
          this.errorMessage.set('Quiz not found.');
        } else {
          this.errorMessage.set(
            'Something went wrong while loading the quiz.'
          );
        }

        // Deactivate the loading indicator.
        this.isLoading.set(false);
      }
    });
  }

  /**
   * Updates the answer selected by the player for a specific question.
   *
   * Creates a copy of the current answer array, updates the answer
   * at the specified question index and stores the updated array
   * in the selectedAnswers signal.
   *
   * @param questionIndex - The zero-based index of the question.
   * @param answer - The answer selected by the player.
   */
  selectAnswer(questionIndex: number, answer: string): void {

    // Copy the current selections so that we do not modify the
    // existing signal array directly.
    // The spread operator (...) copies all elements into a new array.
    const updatedAnswers = [...this.selectedAnswers()];

    // Store the newly selected answer at the corresponding index.
    updatedAnswers[questionIndex] = answer;

    // Update the signal with the new array.
    this.selectedAnswers.set(updatedAnswers);
  }

  /**
   * Submits the player's selected answers to the Flask backend.
   *
   * First checks whether the quiz has already been submitted,
   * whether the required IDs are available and whether every
   * question has been answered.
   *
   * If all checks pass, the answers are sent through QuizService.
   *
   * If the submission succeeds, the returned result is stored.
   * If it fails, an appropriate error message is displayed.
   */
  submitAnswers(): void {

    // Prevent the quiz from being submitted again after a result exists.
    if (this.submissionResult()) {
      return;
    }

    // Retrieve the quiz ID and current player's session ID.
    const quizId = this.quizId();
    const userSessionId = this.sessionService.sessionId();

    // Check that both IDs are available.
    if (!quizId || !userSessionId) {
      this.submissionError.set(
        'Your session or quiz information is missing. Please return to the start.'
      );
      return;
    }

    // Check whether every question has an answer.

    // Retrieve the array containing the player's selected answers.
    const answers = this.selectedAnswers();

    // Check whether at least one question has not been answered.
    if (answers.some(answer => answer === null)) {
      this.submissionError.set(
        'Please answer all questions before submitting.'
      );
      return;
    }

    // Clear previous errors and indicate that submission has started.
    this.submissionError.set('');
    this.isSubmitting.set(true);

    // Send the quiz ID, player session ID and selected answers to Flask.
    this.quizService.submitQuiz(
      quizId,
      userSessionId,
      answers as string[]
    ).subscribe({

      // Executes when Flask successfully evaluates and saves the attempt.
      next: (result) => {
        // Store the result returned by the backend.
        this.submissionResult.set(result);

        // Deactivate the submission indicator.
        this.isSubmitting.set(false);
      },

      // Executes if the submission request fails.
      error: (error) => {
        this.submissionError.set(
          error.error?.error || 'Something went wrong while submitting the quiz.'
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
