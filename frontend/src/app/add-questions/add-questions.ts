import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';

import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';

import { QuizService, QuizQuestion } from '../quiz';

/**
 * Displays the question creation page for a specific quiz.
 *
 * Allows the user to add questions, define one correct answer
 * and provide one or more incorrect answers for each question.
 *
 * The questions are validated and then sent to the Flask backend
 * through QuizService.
 *
 * After the questions have been successfully saved, the user
 * is redirected to the quiz success page.
 */
@Component({
  selector: 'app-add-questions',
  imports: [
    FormsModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
  ],
  templateUrl: './add-questions.html',
  styleUrl: './add-questions.css'
})
export class AddQuestions {

  private router = inject(Router);
  private quizService = inject(QuizService);

  /**
   * Angular service used to retrieve information from the current URL.
   *
   * In this component, it is used to retrieve the quiz ID
   * from the route parameters.
   */
  private route = inject(ActivatedRoute);

  /**
   * Stores the ID of the quiz currently being edited.
   *
   * The ID is retrieved from the URL parameter named 'quizId'.
   * Returns null if the parameter cannot be found.
   *
   * Example URL: /create-quiz/12345/questions
   */
  quizId = this.route.snapshot.paramMap.get('quizId');

  /**
   * Stores all questions currently being created for the quiz.
   *
   * Initially contains one empty question so that the user
   * can immediately start entering information.
   */
  questions: QuizQuestion[] = [
    this.createEmptyQuestion()
  ];

  /**
   * Creates and returns a new empty quiz question.
   *
   * Each question initially contains:
   * - An empty question text.
   * - An empty correct answer.
   * - One empty incorrect-answer field.
   *
   * @returns A new empty question object.
   */
  createEmptyQuestion(): QuizQuestion {
    return {
      question_text: '',
      correct_answer: '',
      incorrect_answers: ['']
    };
  }

  /**
   * Adds another empty incorrect-answer field to a question.
   *
   * @param question - The question to which the answer field should be added.
   */
  addIncorrectAnswer(question: QuizQuestion): void {
    question.incorrect_answers.push('');
  }

  /**
   * Removes an incorrect answer from a question.
   *
   * At least one incorrect-answer field must always remain.
   *
   * @param question - The question from which the answer should be removed.
   * @param index - The array index of the incorrect answer to remove.
   */
  removeIncorrectAnswer(question: QuizQuestion, index: number): void {
    if (question.incorrect_answers.length > 1) {
      question.incorrect_answers.splice(index, 1);
    }
  }

  /**
   * Adds another empty question to the quiz.
   *
   * Uses createEmptyQuestion() to create the new question object
   * before adding it to the questions array.
   */
  addQuestion(): void {
    this.questions.push(this.createEmptyQuestion());
  }

  /**
   * Removes a question from the quiz using its array index.
   *
   * At least one question must always remain in the quiz.
   *
   * @param index - The array index of the question to remove.
   */
  removeQuestion(index: number): void {
    if (this.questions.length > 1) {
      this.questions.splice(index, 1);
    }
  }

  /**
   * Checks whether all questions contain the required information.
   *
   * Every question must have:
   * - Non-empty question text.
   * - A non-empty correct answer.
   * - At least one non-empty incorrect answer.
   *
   * @returns true if all questions are valid; otherwise, false.
   */
  validateQuestions(): boolean {

    // First, check whether at least one question exists.
    if (this.questions.length === 0) {
      return false;
    }

    // Check every question individually.
    for (const question of this.questions) {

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

    // If none of the checks failed, all questions are valid.
    return true;
  }

  /**
   * Validates and saves all quiz questions using the Flask backend.
   *
   * First checks whether all questions contain the required information
   * and whether a quiz ID is available.
   *
   * Then removes unnecessary whitespace and filters out empty
   * incorrect-answer fields.
   *
   * Finally, sends the cleaned questions to Flask through QuizService.
   * If saving succeeds, the user is redirected to the quiz success page.
   * If saving fails, an error message is displayed.
   */
  finishQuiz(): void {

    // Check that all required information has been entered.
    if (!this.validateQuestions()) {
      alert(
        'Please complete every question, provide a correct answer, and enter at least one incorrect answer per question.'
      );
      return;
    }

    // Make sure we have a quiz ID before trying to save.
    if (!this.quizId) {
      alert('Quiz ID is missing. Please try creating the quiz again.');
      return;
    }

    // Store the quiz ID locally so we can use it when navigating.
    const quizId = this.quizId;

    // Create a cleaned version of the questions.
    // Trim unnecessary whitespace and remove empty incorrect-answer fields.
    const cleanedQuestions: QuizQuestion[] = this.questions.map(question => ({
      question_text: question.question_text.trim(),
      correct_answer: question.correct_answer.trim(),
      incorrect_answers: question.incorrect_answers
        .map(answer => answer.trim())
        .filter(answer => answer.length > 0)
    }));

    // Send the cleaned questions to Flask using QuizService.
    this.quizService.saveQuestions(this.quizId, cleanedQuestions).subscribe({

      // Executes when Flask successfully saves the questions.
      next: (response) => {
        console.log('Backend response:', response);

        // Navigate to the success page and include the quiz ID in the URL.
        this.router.navigate(['/quiz-created', quizId]);
      },

      // Executes if the HTTP request fails.
      error: (error) => {
        console.error('Error saving quiz questions:', error);

        alert(
          'Something went wrong while saving your quiz. Please try again.'
        );
      }

    });
  }
}