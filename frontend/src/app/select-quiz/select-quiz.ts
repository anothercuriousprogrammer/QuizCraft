
import { Component, OnInit, inject, signal } from '@angular/core';
import { QuizService, RecentQuiz } from '../quiz';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';

import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';

/**
 * Displays the quiz selection page.
 *
 * Allows users to:
 * - Browse the five most recently published quizzes.
 * - Search for a specific quiz using its ID.
 * - Navigate to the selected quiz to start playing.
 *
 * Implements OnInit to automatically retrieve recent quizzes
 * when the component is initialized.
 */
@Component({
  selector: 'app-select-quiz',

  // Provides Angular's template-driven form functionality
  // and the Angular Material components used in the template.
  imports: [
    FormsModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
  ],

  templateUrl: './select-quiz.html',
  styleUrl: './select-quiz.css'
})
export class SelectQuiz implements OnInit {

  private quizService = inject(QuizService);
  private router = inject(Router);

  /**
   * Stores the quiz ID entered by the user.
   * The value can be connected to an input field using ngModel.
   */
  quizIdInput = '';

  /**
   * Stores an error message if the entered quiz ID is invalid
   * or the corresponding quiz cannot be found.
   *
   * Uses a signal so that changes are automatically reflected
   * in the HTML template.
   *
   * Initially contains an empty string.
   */
  searchError = signal('');

  /**
   * Indicates whether a quiz ID is currently being checked
   * by the Flask backend.
   */
  isSearching = signal(false);

  /**
   * Stores the five most recently published quizzes received from Flask.
   *
   * Uses a signal so that changes to the quiz list are automatically
   * reflected in the HTML template.
   *
   * Initially contains an empty array.
   */
  recentQuizzes = signal<RecentQuiz[]>([]);

  /**
   * Indicates whether the recent quizzes are currently being loaded.
   *
   * Initially set to true because the data has not yet been retrieved.
   */
  isLoading = signal(true);

  /**
   * Stores an error message if retrieving the recent quizzes fails.
   *
   * Uses a signal so that the error message can be displayed
   * automatically in the HTML template.
   *
   * Initially contains an empty string.
   */
  errorMessage = signal('');

  /**
   * Angular lifecycle hook called when the component is initialized.
   *
   * Automatically calls QuizService to retrieve the five most recently
   * published quizzes from the Flask backend.
   */
  ngOnInit(): void {

    // Request the five most recently published quizzes through QuizService.
    this.quizService.getRecentQuizzes().subscribe({

      // Executes when the backend successfully returns the quizzes.
      next: (response) => {

        // Store the received quizzes in the recentQuizzes signal.
        this.recentQuizzes.set(response.quizzes);
        this.isLoading.set(false);
      },

      // Executes if the HTTP request fails.
      error: (error) => {

        // Display the error details in the browser console.
        console.error('Error loading recent quizzes:', error);

        // Store an error message that can be displayed in the HTML template.
        this.errorMessage.set(
          'Could not load recent quizzes. Please try again later.'
        );

        this.isLoading.set(false);
      }

    });
  }

  /**
   * Searches for a quiz using its ID and navigates to it if found.
   *
   * First removes unnecessary whitespace from the entered ID
   * and checks whether the input is empty.
   *
   * Then sends a request through QuizService to retrieve the quiz.
   *
   * If the quiz is found, the user is redirected to the quiz-taking page.
   * If the request fails, an appropriate error message is displayed.
   *
   * @param quizId - The ID of the quiz the user wants to open.
   */
  selectQuizById(quizId: string): void {

    // Remove unnecessary spaces from the entered ID.
    const cleanedQuizId = quizId.trim();

    // Clear any previous error message.
    this.searchError.set('');

    // Do not continue if the input is empty.
    if (!cleanedQuizId) {
      this.searchError.set('Please enter a quiz ID.');
      return;
    }

    // Indicate that the backend request is in progress.
    this.isSearching.set(true);

    // Ask the backend to retrieve the quiz using the entered ID.
    this.quizService.getQuizById(cleanedQuizId).subscribe({

      // Executes when the backend successfully finds the quiz.
      next: (quiz) => {
        this.isSearching.set(false);

        // Navigate to the quiz-taking page.
        this.router.navigate(['/take-quiz', quiz.quiz_id]);
      },

      // Executes if the quiz does not exist or the request fails.
      error: (error) => {
        console.error('Error finding quiz:', error);

        this.isSearching.set(false);

        // Display an error message depending on the HTTP status code.
        if (error.status === 400) {
          this.searchError.set('The quiz ID has an invalid format.');
        } else if (error.status === 404) {
          this.searchError.set('No published quiz was found with this ID.');
        } else {
          this.searchError.set('Could not check the quiz. Please try again later.');
        }
      }
    });
  }

  /** Navigates the user back to the main dashboard. */
  goToDashboard(): void {
    this.router.navigate(['/dashboard']);
  }

}
