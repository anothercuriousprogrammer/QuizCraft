import { Routes } from '@angular/router';
import { Welcome } from './components/welcome/welcome';
import { MainLayout } from './components/layout/main-layout/main-layout';
import { Dashboard } from './components/dashboard/dashboard';
import { CreateQuiz } from './components/create-quiz/create-quiz';
import { AddQuestions } from './components/add-questions/add-questions';
import { QuizCreated } from './components/quiz-created/quiz-created';
import { SelectQuiz } from './components/select-quiz/select-quiz';
import { TakeQuiz } from './components/take-quiz/take-quiz';
import { Leaderboards } from './components/leaderboards/leaderboards';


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
