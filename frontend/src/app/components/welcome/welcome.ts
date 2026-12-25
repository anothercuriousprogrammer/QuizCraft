import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { SessionService } from '../../services/session.service';

import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';


/**
 * Displays the welcome page of the QuizCraft application.
 *
 * Allows the user to enter a username and create a new user session.
 * After a successful login, user is redirected to the dashboard.
 */
@Component({
  imports: [ MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule ],
  selector: 'app-welcome',
  styleUrl: './welcome.css',
  templateUrl: './welcome.html',
})
export class Welcome {
  
  private readonly router = inject(Router);
  private readonly sessionService = inject(SessionService);

  /**
   * Stores the username entered by the user.
   */
  username = signal('');

  /**
   * Creates a new user session using the entered username.
   *
   * Delegates the HTTP request to SessionService.
   * If successful, stores the returned information.
   */
  logIn(username: string): void {

    // Requests SessionService to create a new user session.
    this.sessionService.createSession(username).subscribe({

      // Executes when Flask successfully creates the session.
      next: (response) => {

        console.log('Session created successfully:', response);

        // Redirects the user to the dashboard.
        this.router.navigate(['/dashboard']);
      },

      // Executes if the HTTP request fails.
      error: (error) => {
        console.error('Error creating session:', error);
      }
    });
  }
}
