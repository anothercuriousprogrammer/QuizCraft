import { Component, inject } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';

import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';

/**
 * Displays the success page after a quiz has been created.
 *
 * Retrieves the ID of the newly created quiz from the current URL
 * and provides navigation back to the main dashboard.
 */
@Component({
  selector: 'app-quiz-created',
  imports: [MatCardModule, MatIconModule, MatButtonModule],
  templateUrl: './quiz-created.html',
  styleUrl: './quiz-created.css'
})
export class QuizCreated {

  private route = inject(ActivatedRoute);
  private router = inject(Router);

  /**
   * Stores the ID of the successfully created quiz.
   *
   * The ID is retrieved from the URL parameter named 'quizId'.
   * Returns null if the parameter cannot be found.
   *
   * Example URL: /quiz-success/12345
   */
  quizId = this.route.snapshot.paramMap.get('quizId');

  /**
   * Navigates the user back to the main dashboard.
   */
  returnToDashboard(): void {
    this.router.navigate(['/dashboard']);
  }
}