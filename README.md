# Bulls and Cows

A four-digit guessing game built in Python with an object-oriented game engine and a local browser interface.

![A round against the computer, with the scoreboard and guess history](docs/screenshots/desktop.jpg)

### Game setup

![Game setup with available play modes](docs/screenshots/setup.jpg)

### Mobile gameplay

<img src="docs/screenshots/mobile.jpg" alt="Mobile game showing the current turn, scoreboard and history" width="390">

## How to play

The game generates a four-digit number that does not start with zero. Repeated digits are allowed. A bull is a correct digit in the correct position; a cow is a correct digit in another position. Each matching occurrence counts only once. Bulls earn two points and cows earn one point, preserving the original scoring system. Four bulls win the round.

Play solo, against a computer opponent, or with two to eight players sharing a device. Each player takes a turn; the scoreboard records cumulative points and rounds won. The first player rotates when a new round begins. The computer chooses a remaining candidate and eliminates all numbers inconsistent with its previous feedback. It does not use the hidden answer to choose its guesses.

## Run locally

```bash
python -m venv .venv
```

Activate the environment, then install the dependency and launch the local server:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8080. The application uses one local in-memory game; it is not a network multiplayer service. Scores and history reset when the process stops or a new game is started.

## Engineering

- `engine.py`: pure scoring, player state, turn order, rounds and candidate-elimination opponent.
- `app.py`: Flask routes and local game state.
- `templates/` and `static/`: browser interface.
- `test_game.py`: scoring, repeated digits, validation, game progression, solver and HTTP tests.
- `benchmark.py`: deterministic 100-secret solver evaluation; this is an algorithmic benchmark, not a machine-learning model.
- `package_app.py`: builds an allowlisted ZIP.

Run `python -m unittest -v test_game` and `python benchmark.py`. The benchmark samples secrets using a fixed seed and reports the distribution of guesses needed by the opponent. Run `python package_app.py` to create a standalone application ZIP under `dist/`.

## Measured validation

The deterministic 100-secret benchmark solved all 100 sampled cases, with an average of 6.37 guesses, a median of 6.5 and a maximum of nine. These results describe the fixed sample, not an upper bound on the number of guesses for every possible secret. The [verified validation run](https://github.com/LeonardLeo/Bulls-and-Cows-Game/actions/runs/47911061118) passed all seven automated engine and HTTP tests, built and extracted the ZIP, and successfully exercised the actual browser application at 1280 px and 390 px widths. The screenshots above were captured from that packaged browser application.

## Scope

The browser version uses a single shared game for local play, limits the multiplayer size for readability, and requires no accounts or external service.
