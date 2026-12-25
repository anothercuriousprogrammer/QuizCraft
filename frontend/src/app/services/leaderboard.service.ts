
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { LeaderboardsResponse } from '../models/leaderboard';

/**
 * Handles HTTP communication with the Flask API
 * for retrieving leaderboard information.
 */
@Injectable({
  providedIn: 'root'
})
export class LeaderboardService {

  /** Angular HTTP client used to communicate with Flask. */
  private readonly http = inject(HttpClient);

  /** URL of the Flask leaderboard API. */
  private readonly apiUrl = 'http://127.0.0.1:5001/api/leaderboards';

  /**
   * Retrieves all available leaderboard entries.
   *
   * @returns An Observable containing the leaderboard entries.
   */
  getLeaderboards(): Observable<LeaderboardsResponse> {
    return this.http.get<LeaderboardsResponse>(this.apiUrl);
  }
}
