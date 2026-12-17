"""Synthetic tests for multiclass evaluation metrics."""

from __future__ import annotations

import unittest

from neurodetect.evaluation.metrics import evaluate_predictions


class EvaluationTests(unittest.TestCase):
    def test_perfect_predictions_and_macro_metrics(self) -> None:
        targets = [0, 1, 2, 3] * 2
        metrics = evaluate_predictions(targets, targets)

        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertEqual(metrics["macro_f1"], 1.0)
        self.assertEqual(metrics["confusion_matrix"], [
            [2, 0, 0, 0],
            [0, 2, 0, 0],
            [0, 0, 2, 0],
            [0, 0, 0, 2],
        ])

    def test_mismatched_lengths_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_predictions([0, 1], [0])


if __name__ == "__main__":
    unittest.main()
