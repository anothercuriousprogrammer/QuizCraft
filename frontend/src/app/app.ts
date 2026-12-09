import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';


/**
 * Root component of the QuizCraft application.
 *
 * Acts as the main container in which Angular displays the component
 * associated with the current URL through the RouterOutlet.
 */
@Component({
  // Makes RouterOutlet available inside this component's HTML template.
  imports: [RouterOutlet],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})

// Root component of the application.
// It acts as the main container in which the routed pages are displayed.
export class App {}