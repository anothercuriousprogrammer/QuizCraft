import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { routes } from './app.routes';

/**
 * Global configuration of the QuizCraft application.
 *
 * Registers the providers required by Angular to handle browser errors,
 * application routing and HTTP communication with the Flask backend.
 *
 * @see routes - Route definitions in app.routes.ts.
 */
export const appConfig: ApplicationConfig = {
  // Providers make Angular features and services available
  // throughout the application through dependency injection.
  providers: [
    
    // Registers listeners for errors occurring in the browser.
    provideBrowserGlobalErrorListeners(),
    
    // Configures Angular Router using the routes defined in app.routes.ts.
    provideRouter(routes),
    
    // Makes HttpClient available so services can send HTTP requests to the Flask backend.
    provideHttpClient()
  ]
};
