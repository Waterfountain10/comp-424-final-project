import time
import unittest

from agents.student_agent import REPEAT_PENALTY, SEARCH_BOUND, StudentAgent
from constants import PLAYER_1, PLAYER_2
from helpers import state_key
from tests.fixtures import opponent_threat_state


class RepetitionTests(unittest.TestCase):
    def setUp(self):
        self.agent = StudentAgent()

    def test_repeat_penalty_when_ahead(self):
        board, reserves = opponent_threat_state()
        self.agent._seen_positions.add(state_key(board, reserves, PLAYER_2))

        score = self.agent._repeat_penalty(200, board, reserves, PLAYER_2)

        self.assertEqual(score, 200 - REPEAT_PENALTY)

    def test_no_penalty_when_behind(self):
        board, reserves = opponent_threat_state()
        self.agent._seen_positions.add(state_key(board, reserves, PLAYER_2))

        score = self.agent._repeat_penalty(-200, board, reserves, PLAYER_2)

        self.assertEqual(score, -200)

    def test_no_penalty_for_new_position(self):
        board, reserves = opponent_threat_state()

        score = self.agent._repeat_penalty(200, board, reserves, PLAYER_2)

        self.assertEqual(score, 200)

    def test_history_does_not_change_deeper_search(self):
        board, reserves = opponent_threat_state()
        args = (board, reserves, PLAYER_2, PLAYER_1, PLAYER_2, 2,
                -SEARCH_BOUND, SEARCH_BOUND, time.perf_counter() + 10)
        without_history = self.agent._minimax(*args)

        self.agent._seen_positions.add(state_key(board, reserves, PLAYER_2))
        with_history = self.agent._minimax(*args)

        self.assertEqual(with_history, without_history)

    def test_step_remembers_current_and_next_position(self):
        board, reserves = opponent_threat_state()
        before = state_key(board, reserves, PLAYER_1)

        move = self.agent.step(board.copy(), reserves.copy(), PLAYER_1, PLAYER_2)

        next_board, next_reserves = self.agent._execute_child(board, reserves, PLAYER_1, move)
        self.assertIn(before, self.agent._seen_positions)
        self.assertIn(state_key(next_board, next_reserves, PLAYER_2), self.agent._seen_positions)

    def test_new_agent_starts_with_no_history(self):
        self.assertEqual(len(StudentAgent()._seen_positions), 0)


if __name__ == "__main__":
    unittest.main()