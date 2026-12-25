import { Injectable } from '@angular/core';

import { QuizQuestion } from '../models/quiz';

/**
 * Handles application rules and data preparation related to quizzes.
 *
 * This service contains logic that should not be tied to a particular
 * component or HTML template.
 */
@Injectable({
  providedIn: 'root'
})
export class QuizRulesService {

  /**
   * Checks whether all quiz questions contain the required information.
   *
   * Every question must have:
   * - Non-empty question text.
   * - A non-empty correct answer.
   * - At least one non-empty incorrect answer.
   *
   * @param questions - The questions that should be validated.
   * @returns true if all questions are valid; otherwise, false.
   */
  validateQuestions(questions: QuizQuestion[]): boolean {

    // At least one question must exist.
    if (questions.length === 0) {
      return false;
    }

    // Check every question individually.
    for (const question of questions) {

      // The question text must not be empty.
      if (!question.question_text.trim()) {
        return false;
      }

      // The correct answer must not be empty.
      if (!question.correct_answer.trim()) {
        return false;
      }

      // At least one non-empty incorrect answer is required.
      const hasIncorrectAnswer = question.incorrect_answers.some(
        answer => answer.trim().length > 0
      );

      if (!hasIncorrectAnswer) {
        return false;
      }
    }

    return true;
  }

  /**
   * Prepares quiz questions before they are sent to the backend.
   *
   * Removes unnecessary whitespace from question text and answers.
   * Also removes empty incorrect-answer fields.
   *
   * @param questions - The questions entered by the user.
   * @returns A new array containing the cleaned questions.
   */
  prepareQuestions(questions: QuizQuestion[]): QuizQuestion[] {

    return questions.map(question => ({
      question_text: question.question_text.trim(),
      correct_answer: question.correct_answer.trim(),
      incorrect_answers: question.incorrect_answers
        .map(answer => answer.trim())
        .filter(answer => answer.length > 0)
    }));
  }

  /**
   * Checks whether every quiz question has been answered.
   *
   * @param answers - The answers selected by the player.
   * @returns true if every question has an answer; otherwise, false.
   */
  validateAnswers(answers: (string | null)[]): boolean {

    return answers.length > 0 &&
      answers.every(answer => answer !== null && answer.trim().length > 0);
  }
}
