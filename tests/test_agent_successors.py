import unittest

from agents.student_agent import StudentAgent
from constants import PLAYER_1, PLAYER_2
from helpers import check_winner, copy_state, execute_move, get_valid_moves, new_game
from tests.fixtures import (DANGEROUS_UNCOVER, board_move_win_state, immediate_win_state,
                            opponent_threat_state, uncovering_risk_state)


def play(state, player, move):
    board, reserves = copy_state(*state)
    execute_move(board, reserves, player, move)
    return board, reserves


class FastSuccessorTests(unittest.TestCase):
    def setUp(self):
        self.agent = StudentAgent()

    def assert_child_matches_helpers(self, state, player, move):
        board, reserves = state
        expected_board, expected_reserves = play(state, player, move)
        actual_board, actual_reserves = self.agent._execute_child(board, reserves, player, move)

        self.assertTrue((actual_board == expected_board).all())
        self.assertTrue((actual_reserves == expected_reserves).all())
        self.assertEqual(
            self.agent._find_winner(actual_board, player, move),
            check_winner(expected_board, player),
        )

    def test_matches_helpers_on_fixtures(self):
        states = [
            (immediate_win_state(), PLAYER_1),
            (board_move_win_state(), PLAYER_1),
            (opponent_threat_state(), PLAYER_1),
            (opponent_threat_state(), PLAYER_2),
            (uncovering_risk_state(), PLAYER_1),
        ]
        for state, player in states:
            for move in get_valid_moves(*state, player):
                with self.subTest(player=player, move=move):
                    self.assert_child_matches_helpers(state, player, move)

    def test_uncovering_gives_opponent_the_win(self):
        board, reserves = uncovering_risk_state()
        child_board, _ = self.agent._execute_child(board, reserves, PLAYER_1, DANGEROUS_UNCOVER)
        self.assertEqual(self.agent._find_winner(child_board, PLAYER_1, DANGEROUS_UNCOVER), PLAYER_2)
        
    def test_matches_helpers_through_full_games(self):
        for seed in range(10):
            board, reserves, _, _ = new_game(seed)
            player = PLAYER_1
            for ply in range(60):
                moves = get_valid_moves(board, reserves, player)
                if not moves:
                    break
                for move in moves:
                    self.assert_child_matches_helpers((board, reserves), player, move)
                # fixed but varied move choice so the test is repeatable
                execute_move(board, reserves, player, moves[(ply * 7 + seed) % len(moves)])
                if check_winner(board, player):
                    break
                player = 3 - player

    def test_execute_child_leaves_original_unchanged(self):
        board, reserves = immediate_win_state()
        before_board, before_reserves = copy_state(board, reserves)
        move = get_valid_moves(board, reserves, PLAYER_1)[0]

        self.agent._execute_child(board, reserves, PLAYER_1, move)

        self.assertTrue((board == before_board).all())
        self.assertTrue((reserves == before_reserves).all())


if __name__ == "__main__":
    unittest.main()