import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "backend"))
from parser import parse
from scanner import Scanner
from semantic import analyze


def analyze_source(source):
    tokens, lexical_errors = Scanner(source).scan()
    if lexical_errors:
        raise AssertionError(f"Entrada de teste contém erros léxicos: {lexical_errors}")
    ast, syntax_errors = parse(tokens)
    if syntax_errors or ast is None:
        raise AssertionError(f"Entrada de teste contém erros sintáticos: {syntax_errors}")
    return analyze(ast)


class SemanticAnalyzerTestCase(unittest.TestCase):
    def test_reports_identifier_used_before_assignment(self):
        errors = analyze_source(
            "numero = a\n"
            "if numero > 0:\n"
            "    resultado = numero + 1\n"
            "else:\n"
            "    resultado = 0\n"
        )
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["identificador"], "a")
        self.assertEqual((errors[0]["linha"], errors[0]["coluna"]), (1, 10))
        self.assertEqual(errors[0]["tipo"], "ERRO_SEMANTICO")

    def test_assignment_is_available_to_later_expressions(self):
        self.assertEqual(analyze_source("x = 1\ny = x + 2"), [])

    def test_conditional_assignment_is_available_after_both_branches(self):
        self.assertEqual(
            analyze_source(
                "flag = True\n"
                "if flag:\n"
                "    resultado = 1\n"
                "else:\n"
                "    resultado = 0\n"
                "total = resultado\n"
            ),
            [],
        )

    def test_assignment_in_only_one_branch_is_not_guaranteed_after_if(self):
        errors = analyze_source(
            "flag = True\n"
            "if flag:\n"
            "    resultado = 1\n"
            "total = resultado\n"
        )
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["identificador"], "resultado")
        self.assertEqual(errors[0]["linha"], 4)


if __name__ == "__main__":
    unittest.main()
