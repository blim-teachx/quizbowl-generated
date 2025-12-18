# Quiz Bowl Buzzer Game

## Requirements

Create a Python terminal-based app that implements a quiz buzzer game with the following specifications:

- **Singleplayer only** with 3 sample questions
- **Multiple choice questions** with answers numbered 1-4
- **Character-by-character display** of questions and answers at a configurable rate (default 15 characters per second)
- **Buzz mechanics**: Input `b` to buzz
  - Buzzing before full display is shown = "interrupt" (stops text display until buzz resolved)
  - Player has 5 seconds after buzzing to input an answer
  - Failure to answer within 5 seconds = incorrect answer
  - Only one buzz allowed per question
- **Answer validation**: Only accept answers 1, 2, 3, or 4 (ignore invalid input)
- **Scoring system**:
  - Correct answer: +1 point
  - Incorrect interrupt buzz: -1 point (allows negative scores)
  - Incorrect non-interrupt answer: no point change
- **Question timing**: Ends when buzz resolved or 5 seconds after full display completion
- **Commands** (only when no question is active):
  - `n` or `next`: Move to next question or end game if no questions remain
  - `s <number>` or `speed <number>`: Set display rate in characters per second
  - `s`: Show current display rate
- **Game flow**:
  - Start with explanation message and no active question
  - Input area at bottom of terminal, separate from question/answer text
  - Only accept inputs after pressing Enter
  - Display final score when all questions completed

## Implementation

Run the quiz game with:
```bash
python quiz_buzzer.py
```