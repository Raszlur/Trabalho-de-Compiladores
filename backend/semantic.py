"""Verifica usos de identificadores antes da definição no subconjunto educacional."""


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.errors: list[dict[str, object]] = []

    def analyze(self, ast: dict[str, object]) -> list[dict[str, object]]:
        self._visit(ast, set())
        return self.errors

    def _visit(self, node: dict[str, object], defined: set[str]) -> None:
        node_type = node.get("tipo")
        children = node.get("filhos")
        if not isinstance(children, list):
            return

        if node_type in {"PROGRAMA", "BLOCO"}:
            for child in children:
                if isinstance(child, dict):
                    self._visit(child, defined)
            return

        if node_type == "ATRIBUICAO":
            if children and isinstance(children[0], dict):
                self._visit_expression(children[0], defined)
            attributes = node.get("atributos")
            name = attributes.get("nome") if isinstance(attributes, dict) else None
            if isinstance(name, str):
                defined.add(name)
            return

        if node_type == "CONDICIONAL":
            if not children or not isinstance(children[0], dict):
                return
            self._visit_expression(children[0], defined)
            if len(children) < 2 or not isinstance(children[1], dict):
                return

            if_branch = defined.copy()
            self._visit(children[1], if_branch)
            if len(children) >= 3 and isinstance(children[2], dict):
                else_branch = defined.copy()
                self._visit(children[2], else_branch)
                defined.update(if_branch & else_branch)
            return

        self._visit_expression(node, defined)

    def _visit_expression(self, node: dict[str, object], defined: set[str]) -> None:
        if node.get("tipo") == "IDENTIFICADOR":
            attributes = node.get("atributos")
            name = attributes.get("nome") if isinstance(attributes, dict) else None
            if isinstance(name, str) and name not in defined:
                line = node.get("linha")
                column = node.get("coluna")
                self.errors.append(
                    {
                        "tipo": "ERRO_SEMANTICO",
                        "identificador": name,
                        "linha": line,
                        "coluna": column,
                        "mensagem": (
                            f"Erro semântico na linha {line}, coluna {column}: "
                            f"a variável '{name}' é usada antes de receber um valor."
                        ),
                    }
                )
            return

        children = node.get("filhos")
        if isinstance(children, list):
            for child in children:
                if isinstance(child, dict):
                    self._visit_expression(child, defined)


def analyze(ast: dict[str, object]) -> list[dict[str, object]]:
    return SemanticAnalyzer().analyze(ast)
