/**
 * Defines the structure of the response returned by Flask
 * after successfully creating a user session.
 */
export interface CreateSessionResponse {
  session_id: string;
  username: string;
}