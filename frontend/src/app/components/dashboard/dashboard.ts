
import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';

import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';

/**
 * Displays the QuizCraft dashboard.
 *
 * Provides navigation to the main application features:
 * creating quizzes, solving quizzes and viewing leaderboards.
 */
@Component({
  imports: [
    MatCardModule,
    MatIconModule,
    MatButtonModule,
  ],
  selector: 'app-dashboard',
  styleUrl: './dashboard.css',
  templateUrl: './dashboard.html',
})
export class Dashboard {

  /** Angular Router used for navigation between pages. */
  private readonly router = inject(Router);

  /** Navigates to the quiz creation page. */
  openCreateQuiz(): void {
    this.router.navigate(['/create-quiz']);
  }

  /** Navigates to the quiz selection page. */
  openSolveQuiz(): void {
    this.router.navigate(['/select-quiz']);
  }

  /** Navigates to the leaderboard page. */
  openLeaderboards(): void {
    this.router.navigate(['/leaderboards']);
  }
}
