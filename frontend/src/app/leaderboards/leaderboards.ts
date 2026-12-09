import { Component, OnInit, inject, signal } from '@angular/core';
import { DatePipe } from '@angular/common';
import { Router } from '@angular/router';
import { QuizService, LeaderboardEntry } from '../quiz';

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';

/**
 * Displays the leaderboard page of the QuizCraft application.
 *
 * Retrieves leaderboard information from the Flask backend
 * and displays the information to the user.
 *
 * Implements OnInit to load the leaderboard data automatically
 * when the component is initialized.
 */
@Component({
  // Makes Angular's DatePipe available in the HTML template.
  // DatePipe is used to format dates for display.
  imports: [DatePipe, MatCardModule, MatButtonModule],
  selector: 'app-leaderboards',
  styleUrl: './leaderboards.css',
  templateUrl: './leaderboards.html',
})
export class Leaderboards implements OnInit {

  private quizService = inject(QuizService);
  private router = inject(Router);

  /**
   * Stores the leaderboard entries received from Flask in a signal.
   * Initially contains an empty array.
   */
  leaderboards = signal<LeaderboardEntry[]>([]);

  /**
   * Indicates whether the leaderboard data is currently being loaded.
   * Initially set to true because the data has not yet been retrieved.
   */
  isLoading = signal(true);

  /** Stores an error message if retrieving the leaderboard data fails. */
  errorMessage = signal('');

  /**
   * Angular lifecycle hook called when the component is initialized.
   *
   * Automatically calls loadLeaderboards() to retrieve the leaderboard
   * data when the user opens the leaderboard page.
   */
  ngOnInit(): void {
    this.loadLeaderboards();
  }

  /**
   * Retrieves all leaderboard entries from the Flask backend.
   *
   * First activates the loading state and clears any previous error message.
   *
   * Then requests the leaderboard data through QuizService.
   *
   * If the request succeeds, the received entries are stored in the
   * leaderboards signal and the loading state is deactivated.
   *
   * If the request fails, an error message is stored and the loading
   * state is also deactivated.
   */
  loadLeaderboards(): void {
    
    // Activate the loading state while the request is being processed.
    this.isLoading.set(true);
    
    // Clear any previous error message.
    this.errorMessage.set('');

    // Request the leaderboard entries from Flask through QuizService.
    this.quizService.getLeaderboards().subscribe({
      next: (response) => {
        
        // Store the received leaderboard entries in the signal.
        this.leaderboards.set(response.leaderboards);
        
        // Deactivate the loading state.
        this.isLoading.set(false);
      },
      error: (error) => {
        // Write the error details to the browser console.
        console.error('Error loading leaderboards:', error);
        
        // Store an error message that can be displayed in the HTML template.
        this.errorMessage.set(
          'Could not load the leaderboards. Please try again later.'
        );
        
        // Deactivate the loading state.
        this.isLoading.set(false);
      }
    });
  }

  /** Navigates the user back to the main dashboard. */
  goToDashboard(): void {
  this.router.navigate(['/dashboard']);
  }
}
