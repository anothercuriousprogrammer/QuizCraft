import { ComponentFixture, TestBed } from '@angular/core/testing';
import { QuizCreated } from './quiz-created';

describe('QuizCreated', () => {
  let component: QuizCreated;
  let fixture: ComponentFixture<QuizCreated>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [QuizCreated],
    }).compileComponents();

    fixture = TestBed.createComponent(QuizCreated);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
