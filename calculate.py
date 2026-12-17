def calculate(expression: str) -> dict:
    """
    Evaluate a basic arithmetic expression.

    Args:
        expression: Arithmetic expression such as '250 * 18'.

    Returns:
        Dictionary containing the calculated result.
    """
    import ast
    import operator

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return operations[type(node.op)](
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -evaluate(node.operand)

        raise ValueError("Unsupported expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return {"result": evaluate(tree)}
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
        return {"error": "Invalid or unsupported calculation"}
