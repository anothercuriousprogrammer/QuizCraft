import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';

/**
 * Defines the structure of the response returned by Flask
 * after successfully creating a user session.
 */
export interface CreateSessionResponse {
  session_id: string;
  username: string;
}

/**
 * Manages the user's session information.
 *
 * Communicates with the Flask session API and stores the
 * current user's session ID and username in the browser.
 */
@Injectable({
  providedIn: 'root'
})
export class SessionService {

  /**
   * Angular HTTP client used to communicate with Flask.
   */
  private http = inject(HttpClient);

  /**
   * URL of the Flask endpoint responsible for creating user sessions.
   */
  private apiUrl = 'http://127.0.0.1:5001/api/user-sessions';

  /** Stores the current user's session ID. */
  sessionId = signal<string | null>(null);

  /** Stores the current user's username. */
  username = signal<string | null>(null);

  /**
   * Creates a new user session through the Flask backend.
   *
   * After receiving a successful response, updates the 
   * session ID and username signals.
   *
   * @param username - Username entered by the user.
   * @returns An Observable containing the backend's response.
   */
  createSession(username: string): Observable<CreateSessionResponse> {

    return this.http.post<CreateSessionResponse>(
      this.apiUrl,
      { username: username }
    ).pipe(

      // Executes when Flask successfully returns the response.
      tap((response) => {

        // Updates the Angular signals.
        this.sessionId.set(response.session_id);
        this.username.set(response.username);
      })
    );
  }
}