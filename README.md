# QuizCraft ####################################

QuizCraft is a web application that allows users to create, publish, and solve quizzes. 
It also provides leaderboards displaying the highest scores achieved for each quiz.

The application consists of an Angular frontend, a Flask backend, and a MongoDB database.

## Technologies Used ################################

- **Frontend:** Angular 22, TypeScript, Angular Material, HTML, CSS
- **Backend:** Python 3.13, Flask, Flask-CORS
- **Database:** MongoDB
- **Database connection:** PyMongo

## Prerequisites ###################################

Before installing the application, make sure the following software is installed:

- Python 3.13
- Node.js and npm
- Angular CLI
- MongoDB

MongoDB must be running locally and accessible at `mongodb://localhost:27017/`.

## Installation ##################################

Clone or download the project and open its root directory in a terminal.

### 1. Backend Setup ##############################

Navigate to the backend directory:
cd backend


Create a Python virtual environment:
py -m venv .venv


Activate the virtual environment:
.\.venv\Scripts\Activate.ps1


Install the required Python packages:
py -m pip install -r requirements.txt


### 2. Frontend Setup ##############################

Open a second terminal and navigate to the frontend directory:
cd frontend


Install the required npm packages:
npm install


### 3. Running Backend Tests #######################

Navigate to the backend directory (if you are not already there):
cd backend

Activate the Python virtual environment (if it is not already activated):
.\.venv\Scripts\Activate.ps1

Run the automated backend tests:
py -m pytest

All 38 tests should pass successfully.


## Running the Application ######################

Both the backend and frontend must be running to use the application.

### 1. Start the Backend #######################

Make sure MongoDB is running.

In the backend terminal, activate the virtual environment if it is not already activated:
.\.venv\Scripts\Activate.ps1


Start the Flask development server:
py app.py


The backend will be available at:
http://127.0.0.1:5001


### 2. Start the Frontend ################################

In the second terminal, navigate to the frontend directory:
cd frontend


Start the Angular development server:
npx ng serve --open


The application will automatically open in the browser at:
http://localhost:4200

## Application Features ###########################

- Create quizzes with a title and description.
- Add questions with correct and incorrect answer options.
- Publish quizzes for other users to solve.
- Find quizzes using their ID or browse recently published quizzes.
- Solve quizzes with randomized answer options.
- View leaderboards showing the highest scores achieved for each quiz.

## Database #################################

The application uses a local MongoDB database named `quizcraft`.

The following collections are used:

- `user_sessions`
- `quizzes`
- `quiz_attempts`
- `quiz_leaderboards`

The database and collections are created automatically when the application first writes data to MongoDB.

## Stopping the Application

To stop either development server, press `Ctrl + C` in its respective terminal.