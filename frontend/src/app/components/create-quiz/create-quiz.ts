import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';

import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';

import { SessionService } from '../../services/session.service';
import { QuizService } from '../../services/quiz.service';

/**
 * Displays the quiz creation page.
 *
 * Allows the user to enter a quiz title and description.
 * The component sends this information through QuizService to the Flask backend.
 *
 * After the quiz is successfully created, the user is redirected
 * to the page where they can add questions to the quiz.
 */
@Component({
  // Modules required by the template.
  imports: [
    FormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
  ],

  selector: 'app-create-quiz',
  styleUrl: './create-quiz.css',
  templateUrl: './create-quiz.html',
})
export class CreateQuiz {

  private readonly router = inject(Router);
  private readonly quizService = inject(QuizService);
  private readonly sessionService = inject(SessionService);

  /** Stores the title entered by the user. */
  title = '';

  /** Stores the description entered by the user. */
  description = '';

  /** Indicates whether the quiz creation request is in progress. */
  isLoading = false;

  /** Stores an error message if quiz creation fails. */
  errorMessage = '';

  /**
   * Creates a new quiz and navigates to the question creation page.
   *
   * Checks that a user session exists, prepares the quiz data
   * and delegates the creation request to QuizService.
   *
   * @returns Nothing if the required session information is missing.
   */
  continueToQuestions(): void {

    // Remove unnecessary whitespace from the beginning and end.
    this.title = this.title.trim();
    this.description = this.description.trim();

    // Retrieve the session ID from SessionService.
    const sessionId = this.sessionService.sessionId();

    // Make sure a user session exists.
    if (!sessionId) {
      this.errorMessage = 'Your session could not be found. Please log in again.';
      return;
    }

    // Prepare the data that Flask expects.
    const createQuizData = {
      title: this.title,
      description: this.description,
      user_session_id: sessionId
    };

    // Show that the request is being processed.
    this.isLoading = true;
    this.errorMessage = '';

    this.quizService.createQuiz(createQuizData).subscribe({

      // This function runs if Flask successfully creates the quiz.
      next: (response) => {
        console.log('Quiz created:', response);

        this.isLoading = false;

        // Navigate to the next page using the new quiz ID.
        this.router.navigate(['/create-quiz', response.quiz_id, 'questions']);
      },

      // This function runs if Flask returns an error.
      error: (error) => {
        console.error('Error creating quiz:', error);

        // Use the error message returned by Flask, if available.
        // Otherwise, display a generic error message.
        this.errorMessage =
          error.error?.error || 'Something went wrong while creating the quiz.';

        // Reset the loading state because the request has failed.
        this.isLoading = false;
      }
    });
  }
}