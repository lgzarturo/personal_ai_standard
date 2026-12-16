"""Pruebas sin red de los límites de contexto de Codex."""

import unittest

from scripts.context_budget import check_budget, compact_block, has_new_reason


class ContextBudgetTests(unittest.TestCase):
    def test_compact_block(self):
        document = "# Codex\n```text\nPAIS\n```\n"
        self.assertEqual(compact_block(document), "PAIS")
        for invalid in ("", document * 2):
            with self.assertRaises(ValueError):
                compact_block(invalid)

    def test_growth(self):
        check_budget(110, 100)
        check_budget(111, 100, justified=True)
        with self.assertRaises(ValueError):
            check_budget(111, 100)

    def test_hard_limits_apply_even_with_reason(self):
        check_budget(200, global_tokens=1200)
        with self.assertRaises(ValueError):
            check_budget(201, 199, justified=True)
        with self.assertRaises(ValueError):
            check_budget(100, global_tokens=1201)

    def test_only_new_substantive_reason_qualifies(self):
        reason = "- Context-budget: Incluir la referencia al perfil específico para evitar lecturas dobles."
        section = "## Sin publicar\n\n"
        self.assertTrue(has_new_reason(section, section + reason))
        self.assertFalse(has_new_reason("", section + reason[2:]))
        self.assertFalse(has_new_reason("", section + "## v1.0.0\n" + reason))
        self.assertFalse(has_new_reason(reason, section + reason))
        for text in ("Context-budget:", "- Context-budget: sí", reason, "  " + reason,
                     "Context-budget: -------------------------------------"):
            with self.subTest(text=text):
                self.assertFalse(has_new_reason(reason, text))
