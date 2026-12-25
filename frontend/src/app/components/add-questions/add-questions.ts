import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';

import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';

import { QuizService } from '../../services/quiz.service';
import { QuizQuestion } from '../../models/quiz';
import { QuizRulesService } from '../../services/quiz-rules.service';

/**
 * Manages the question creation form for a quiz.
 *
 * Allows users to add questions and define one correct answer
 * and multiple incorrect answers for each question.
 *
 * Uses QuizRulesService to validate and prepare the questions
 * and QuizService to save them through the backend API.
 *
 * After successfully saving the questions, the user is
 * redirected to the quiz confirmation page.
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

  private readonly router = inject(Router);
  private readonly quizService = inject(QuizService);
  private readonly quizRulesService = inject(QuizRulesService);

  /**
   * Provides access to information from the current route.
   *
   * Used to retrieve the quiz ID from the URL parameters.
   */
  private readonly route = inject(ActivatedRoute);

  /**
   * ID of the quiz to which the questions will be added.
   *
   * Retrieved from the 'quizId' route parameter.
   * Returns null if the parameter is not present.
   *
   * Example URL: /create-quiz/12345/questions
   */
  readonly quizId = this.route.snapshot.paramMap.get('quizId');

  /**
   * Stores the questions currently being created.
   *
   * Starts with one empty question so the user can immediately
   * begin entering information.
   */
  questions: QuizQuestion[] = [
    this.createEmptyQuestion()
  ];

  /**
   * Creates an empty question with one incorrect-answer field.
   *
   * @returns A new question object with empty values.
   */
  createEmptyQuestion(): QuizQuestion {
    return {
      question_text: '',
      correct_answer: '',
      incorrect_answers: ['']
    };
  }

  /**
   * Adds an empty incorrect-answer field to the specified question.
   *
   * @param question - The question to which the field will be added.
   */
  addIncorrectAnswer(question: QuizQuestion): void {
    question.incorrect_answers.push('');
  }

  /**
   * Removes an incorrect-answer field from the specified question.
   *
   * Ensures that at least one incorrect-answer field remains.
   *
   * @param question - The question from which the field will be removed.
   * @param index - The index of the incorrect answer to remove.
   */
  removeIncorrectAnswer(question: QuizQuestion, index: number): void {
    if (question.incorrect_answers.length > 1) {
      question.incorrect_answers.splice(index, 1);
    }
  }

  /**
   * Adds a new empty question to the quiz.
   */
  addQuestion(): void {
    this.questions.push(this.createEmptyQuestion());
  }

  /**
   * Removes a question from the quiz.
   *
   * Ensures that at least one question remains.
   *
   * @param index - The index of the question to remove.
   */
  removeQuestion(index: number): void {
    if (this.questions.length > 1) {
      this.questions.splice(index, 1);
    }
  }

  /**
   * Validates and saves the quiz questions.
   *
   * Checks the questions using QuizRulesService and ensures
   * that a valid quiz ID is available.
   *
   * Prepares the questions for submission and sends them
   * to the backend through QuizService.
   *
   * Navigates to the quiz confirmation page after a successful save.
   */
  finishQuiz(): void {

    // Validate the questions against the application's quiz rules.
    if (!this.quizRulesService.validateQuestions(this.questions)) {
      alert(
        'Please complete every question, provide a correct answer, and enter at least one incorrect answer per question.'
      );
      return;
    }

    // Ensure that a quiz ID is available before saving.
    if (!this.quizId) {
      alert('Quiz ID is missing. Please try creating the quiz again.');
      return;
    }

    // Prepare the questions by using the QuizRulesService.
    const cleanedQuestions = this.quizRulesService.prepareQuestions(this.questions);

    // Send the prepared questions to the backend.
    this.quizService.saveQuestions(this.quizId, cleanedQuestions).subscribe({

      // Handle a successful response from the backend.
      next: () => {

        // Navigate to the confirmation page.
        this.router.navigate(['/quiz-created', this.quizId]);
      },

      // Handle errors returned by the API request.
      error: (error) => {
        console.error('Error saving quiz questions:', error);

        alert(
          'Something went wrong while saving your quiz. Please try again.'
        );
      }

    });
  }
}
