
import random

from django.shortcuts import render, redirect

from .models import GameHistory


# Difficulty levels and maximum numbers
DIFFICULTY_LEVELS = {
    'easy': 50,
    'medium': 100,
    'hard': 200,
}


# Base scores for each difficulty
BASE_POINTS = {
    'easy': 50,
    'medium': 100,
    'hard': 200,
}


# Start a new game
def start_new_game(request, difficulty='medium'):

    max_number = DIFFICULTY_LEVELS.get(difficulty, 100)

    request.session['difficulty'] = difficulty

    request.session['max_number'] = max_number

    request.session['secret_number'] = random.randint(
        1, max_number
    )

    request.session['attempts'] = 0

    request.session['game_over'] = False

    request.session['score'] = 0

    request.session['bonus_points'] = 0

    request.session['message'] = (
        "Your hint will appear here!"
    )

    request.session['message_type'] = 'info'


# Home page and game logic
def home(request):

    # Start the first game
    if 'secret_number' not in request.session:

        start_new_game(request)

    if request.method == 'POST':

        # Change difficulty
        if 'difficulty' in request.POST:

            difficulty = request.POST.get(
                'difficulty', 'medium'
            )

            if difficulty in DIFFICULTY_LEVELS:

                start_new_game(request, difficulty)

            return redirect('home')

        # Restart game
        if 'restart' in request.POST:

            difficulty = request.session.get(
                'difficulty', 'medium'
            )

            start_new_game(request, difficulty)

            request.session['message'] = (
                "New game started! Good luck!"
            )

            return redirect('home')

        # Process player's guess
        if not request.session.get(
            'game_over', False
        ):

            guess = request.POST.get(
                'guess', ''
            ).strip()

            max_number = request.session['max_number']

            if not guess.isdigit():

                request.session['message'] = (
                    "Please enter a valid number!"
                )

                request.session['message_type'] = 'error'

            else:

                guess = int(guess)

                # Validate number range
                if guess < 1 or guess > max_number:

                    request.session['message'] = (
                        f"Enter a number between 1 and {max_number}!"
                    )

                    request.session['message_type'] = 'error'

                else:

                    # Increase attempts
                    request.session['attempts'] += 1

                    secret_number = request.session[
                        'secret_number'
                    ]

                    # Too Low
                    if guess < secret_number:

                        request.session['message'] = (
                            "📉 Too Low! Try a higher number."
                        )

                        request.session['message_type'] = 'low'

                    # Too High
                    elif guess > secret_number:

                        request.session['message'] = (
                            "📈 Too High! Try a lower number."
                        )

                        request.session['message_type'] = 'high'

                    # Correct Guess
                    else:

                        attempts = request.session['attempts']

                        difficulty = request.session['difficulty']

                        base_score = BASE_POINTS[difficulty]

                        # Calculate bonus points
                        bonus_points = max(
                            0, (11 - attempts) * 10
                        )

                        final_score = (
                            base_score + bonus_points
                        )

                        # Save score in session
                        request.session['score'] = final_score

                        request.session['bonus_points'] = bonus_points

                        # Winning message
                        request.session['message'] = (
                            f"🎉 Congratulations! You guessed it "
                            f"in {attempts} attempts!"
                        )

                        request.session['message_type'] = 'success'

                        request.session['game_over'] = True

                        # Save completed game in database
                        GameHistory.objects.create(

                            difficulty=difficulty,

                            secret_number=secret_number,

                            attempts=attempts,

                            score=final_score

                        )

        return redirect('home')

    # Homepage context
    context = {

        'attempts': request.session.get(
            'attempts', 0
        ),

        'message': request.session.get(
            'message', ''
        ),

        'message_type': request.session.get(
            'message_type', 'info'
        ),

        'game_over': request.session.get(
            'game_over', False
        ),

        'max_number': request.session.get(
            'max_number', 100
        ),

        'difficulty': request.session.get(
            'difficulty', 'medium'
        ),

        'secret_number': request.session.get(
            'secret_number'
        ),

        'score': request.session.get(
            'score', 0
        ),

        'bonus_points': request.session.get(
            'bonus_points', 0
        ),
    }

    return render(
        request,
        'game/home.html',
        context
    )


# Game history page
def history(request):

    games = GameHistory.objects.all()

    total_games = games.count()

    best_score = max(
        (game.score for game in games),
        default=0
    )

    context = {

        'games': games,

        'total_games': total_games,

        'best_score': best_score,

    }

    return render(
        request,
        'game/history.html',
        context
    )
