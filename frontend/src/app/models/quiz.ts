/**
 * Defines the information required to create a new quiz.
 */
export interface CreateQuizRequest {
  title: string;
  description: string;
  user_session_id: string;
}

/**
 * Defines the response returned by Flask after creating a quiz.
 */
export interface CreateQuizResponse {
  quiz_id: string;
  status: string;
}

/**
 * Defines the structure of a quiz question.
 *
 * Contains the question text, one correct answer
 * and one or more incorrect answers.
 */
export interface QuizQuestion {
  question_text: string;
  correct_answer: string;
  incorrect_answers: string[];
}

/**
 * Defines the response returned by Flask after saving quiz questions.
 */
export interface SaveQuestionsResponse {
  quiz_id: string;
  question_count: number;
}

/**
 * Defines the structure of a quiz displayed in the recently created quizzes list.
 *
 * Contains the quiz ID, title, author's username and creation date.
 */
export interface RecentQuiz {
  quiz_id: string;
  title: string;
  author: string;
  created_at: string;
}

/**
 * Defines the response returned by Flask when retrieving recent quizzes.
 *
 * Contains an array of recently published quizzes.
 */
export interface RecentQuizzesResponse {
  quizzes: RecentQuiz[];
}

/**
 * Defines the complete quiz information returned to a player.
 *
 * Contains the quiz details and an array of playable questions.
 * The correct answers are deliberately excluded from this structure.
 */
export interface PlayableQuiz {
  quiz_id: string;
  title: string;
  description: string;
  author: string;
  questions: PlayableQuizQuestion[];
}

/**
 * Defines the structure of a question returned to a player taking a quiz.
 *
 * Contains the question text and an array of answer options.
 * The correct answer is not identified or exposed separately.
 */
export interface PlayableQuizQuestion {
  question_text: string;
  options: string[];
}

/**
 * Defines the response returned by Flask after a player submits a quiz.
 *
 * Contains the attempt ID, achieved score and total number of questions.
 */
export interface QuizAttemptResponse {
  message: string;
  attempt_id: string;
  score: number;
  total_questions: number;
}