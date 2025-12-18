#!/usr/bin/env python3
"""
Quiz Bowl Buzzer Game - Terminal-based singleplayer quiz game
"""

import threading
import time
import sys
import select
import os
import re


class QuizBuzzerGame:
    def __init__(self):
        # Sample questions - each with question text, options, and correct answer (1-4)
        self.questions = [
            {
                "question": "What is the capital of France?",
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "correct": 3
            },
            {
                "question": "Which planet is known as the Red Planet?",
                "options": ["Venus", "Mars", "Jupiter", "Saturn"],
                "correct": 2
            },
            {
                "question": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"],
                "correct": 2
            }
        ]

        # Game state
        self.current_question_idx = -1  # Start with no question
        self.score = 0
        self.display_rate = 15  # characters per second
        self.game_active = True

        # Question state
        self.question_active = False
        self.display_thread = None
        self.display_text = ""
        self.display_complete = False
        self.buzzed = False
        self.interrupt = False
        self.buzz_time = None
        self.question_timeout = None

        # Input handling
        self.input_buffer = ""

    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')

    def print_game_area(self):
        """Print the question and answer area"""
        self.clear_screen()
        print("=== QUIZ BOWL BUZZER GAME ===\n")

        if self.current_question_idx == -1:
            print("Welcome to Quiz Bowl Buzzer!")
            print("\nCommands:")
            print("  b              - Buzz in during a question")
            print("  n, next        - Move to next question")
            print("  s              - Show current display speed")
            print("  s <num>, speed <num> - Set display speed (chars/sec)")
            print(f"\nCurrent display speed: {self.display_rate} chars/sec")
            print(f"Score: {self.score}")
            print("\nType 'n' or 'next' to start the first question.")
        else:
            question_data = self.questions[self.current_question_idx]
            print(f"Question {self.current_question_idx + 1}:")
            print(self.display_text)

            if self.buzzed:
                print(f"\nBUZZED! ({'INTERRUPT' if self.interrupt else 'NORMAL'})")
                print("Enter your answer (1-4) within 5 seconds:")
            elif self.display_complete and not self.question_active:
                print("\nQuestion complete. Type 'n' or 'next' for next question.")

            print(f"\nScore: {self.score}")
            print(f"Display speed: {self.display_rate} chars/sec")

        print("\n" + "="*50)
        print("Input: ", end="", flush=True)

    def display_text_char_by_char(self, full_text):
        """Display text one character at a time at the configured rate"""
        self.display_text = ""
        self.display_complete = False
        self.interrupt = False

        for i, char in enumerate(full_text):
            if self.buzzed:
                # If buzzed during display, mark as interrupt and stop
                self.interrupt = True
                break

            self.display_text += char
            self.print_game_area()
            time.sleep(1.0 / self.display_rate)

        if not self.interrupt:
            self.display_complete = True

            # Start 5-second timeout for the question if not buzzed
            if not self.buzzed:
                self.question_timeout = time.time() + 5

    def start_question(self):
        """Start displaying the current question"""
        if self.current_question_idx >= len(self.questions):
            return False

        question_data = self.questions[self.current_question_idx]

        # Format the full question text
        full_text = question_data["question"] + "\n\n"
        for i, option in enumerate(question_data["options"], 1):
            full_text += f"{i}. {option}\n"

        self.question_active = True
        self.buzzed = False
        self.interrupt = False
        self.buzz_time = None
        self.question_timeout = None

        # Start display thread
        self.display_thread = threading.Thread(target=self.display_text_char_by_char, args=(full_text,))
        self.display_thread.daemon = True
        self.display_thread.start()

        return True

    def handle_buzz(self):
        """Handle player buzzing"""
        if not self.question_active or self.buzzed:
            return  # Can't buzz if no question active or already buzzed

        self.buzzed = True
        self.buzz_time = time.time()
        # Determine interrupt status immediately so UI shows correct buzz type
        # If the display thread is still running, this is an interrupt; otherwise it's a normal buzz
        if self.display_thread is not None and self.display_thread.is_alive():
            self.interrupt = True
        else:
            self.interrupt = False

        self.print_game_area()

    def handle_answer(self, answer):
        """Handle player's answer to a buzz"""
        if not self.buzzed or self.buzz_time is None:
            return

        try:
            answer_num = int(answer)
            if answer_num not in [1, 2, 3, 4]:
                return  # Invalid answer, ignore
        except ValueError:
            return  # Not a number, ignore

        question_data = self.questions[self.current_question_idx]
        correct = question_data["correct"]

        if answer_num == correct:
            self.score += 1
        elif self.interrupt:
            self.score -= 1

        # Question is now complete
        self.question_active = False
        self.buzzed = False
        self.print_game_area()

    def check_timeouts(self):
        """Check for timeouts (buzz answer timeout, question timeout)"""
        current_time = time.time()

        # Check buzz timeout
        if self.buzzed and self.buzz_time and current_time - self.buzz_time > 5:
            # Timeout - treat as incorrect answer
            if self.interrupt:
                self.score -= 1
            self.question_active = False
            self.buzzed = False
            self.print_game_area()

        # Check question timeout
        if self.question_timeout and current_time > self.question_timeout and self.question_active:
            self.question_active = False
            self.print_game_area()

    def next_question(self):
        """Move to the next question"""
        if self.question_active:
            return  # Can't move if question still active

        self.current_question_idx += 1

        if self.current_question_idx >= len(self.questions):
            # Game over
            self.game_active = False
            self.clear_screen()
            print("=== GAME OVER ===")
            print(f"Final Score: {self.score}")
            print(f"You answered {len(self.questions)} questions.")
            return

        self.start_question()

    def set_display_rate(self, rate_str):
        """Set the display rate"""
        try:
            rate = int(rate_str)
            if rate > 0:
                self.display_rate = rate
                print(f"Display rate set to {rate} chars/sec")
            else:
                print("Display rate must be positive")
        except ValueError:
            print("Invalid rate - must be a number")

    def show_current_rate(self):
        """Show current display rate"""
        print(f"Current display rate: {self.display_rate} chars/sec")

    def process_command(self, command):
        """Process a command input"""
        command = command.strip().lower()

        if command == "b":
            self.handle_buzz()
        elif command in ["n", "next"]:
            self.next_question()
        elif command == "s":
            self.show_current_rate()
        elif command.startswith("s ") or command.startswith("speed "):
            parts = command.split()
            if len(parts) == 2:
                self.set_display_rate(parts[1])
        elif self.buzzed and command in ["1", "2", "3", "4"]:
            self.handle_answer(command)
        else:
            print("Unknown command")

    def run(self):
        """Main game loop"""
        self.print_game_area()

        while self.game_active:
            # Check for timeouts
            self.check_timeouts()

            # Check for input (non-blocking)
            if select.select([sys.stdin], [], [], 0.1)[0]:
                try:
                    line = sys.stdin.readline().strip()
                    if line:
                        self.process_command(line)
                        if self.game_active:  # Only reprint if game still active
                            self.print_game_area()
                except KeyboardInterrupt:
                    break

        print("\nThanks for playing!")


def main():
    game = QuizBuzzerGame()
    game.run()


if __name__ == "__main__":
    main()
