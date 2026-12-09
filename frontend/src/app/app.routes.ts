import { Routes } from '@angular/router';
import { Welcome } from './welcome/welcome';
import { MainLayout } from './layout/main-layout/main-layout';
import { Dashboard } from './dashboard/dashboard';
import { CreateQuiz } from './create-quiz/create-quiz';
import { AddQuestions } from './add-questions/add-questions';
import { QuizCreated } from './quiz-created/quiz-created';
import { SelectQuiz } from './select-quiz/select-quiz';
import { TakeQuiz } from './take-quiz/take-quiz';
import { Leaderboards } from './leaderboards/leaderboards';


export const routes: Routes = [

  // Welcome page: displayed without the shared application layout.
  { path: '', component: Welcome },

  // Main application pages: displayed inside MainLayout.
  {
    path: '',
    component: MainLayout,
    children: [

      { path: 'dashboard', component: Dashboard },

      { path: 'create-quiz', component: CreateQuiz },

      { path: 'create-quiz/:quizId/questions', component: AddQuestions },

      { path: 'quiz-created/:quizId', component: QuizCreated },

      { path: 'select-quiz', component: SelectQuiz },

      { path: 'take-quiz/:quizId', component: TakeQuiz },

      { path: 'leaderboards', component: Leaderboards }

    ]
  }
];
