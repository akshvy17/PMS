import ast
from collections import Counter

class HalsteadAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.operators = []
        self.operands = []

    def visit_BinOp(self, node):
        self.operators.append(type(node.op).__name__)
        self.visit(node.left)
        self.visit(node.right)

    def visit_UnaryOp(self, node):
        self.operators.append(type(node.op).__name__)
        self.visit(node.operand)

    def visit_BoolOp(self, node):
        self.operators.append(type(node.op).__name__)
        for val in node.values:
            self.visit(val)

    def visit_Compare(self, node):
        for op in node.ops:
            self.operators.append(type(op).__name__)
        self.visit(node.left)
        for comparator in node.comparators:
            self.visit(comparator)

    def visit_Assign(self, node):
        self.operators.append('=')
        for target in node.targets:
            self.visit(target)
        self.visit(node.value)

    def visit_Call(self, node):
        self.operators.append('function_call')
        self.visit(node.func)
        for arg in node.args:
            self.visit(arg)

    def visit_Name(self, node):
        self.operands.append(node.id)

    def visit_Constant(self, node):
        self.operands.append(str(node.value))


def analyze_halstead(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())

    analyzer = HalsteadAnalyzer()
    analyzer.visit(tree)

    operators = analyzer.operators
    operands = analyzer.operands

    distinct_operators = len(set(operators))
    distinct_operands = len(set(operands))
    total_operators = len(operators)
    total_operands = len(operands)

    return {
        "Distinct Operators": {"symbol": "η₁", "meaning": "Unique operators used in code", "count": distinct_operators},
        "Distinct Operands": {"symbol": "η₂", "meaning": "Unique operands used in code", "count": distinct_operands},
        "Total Operators": {"symbol": "N₁", "meaning": "Total occurrences of operators", "count": total_operators},
        "Total Operands": {"symbol": "N₂", "meaning": "Total occurrences of operands", "count": total_operands}
    }


def generate_html_table(metrics, output_file="halstead_table.html"):
    html = """
    <html>
    <head>
        <title>Halstead Metrics Table</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f7f9fc; margin: 20px; }
            h1 { color: #333; }
            table { border-collapse: collapse; width: 70%; margin: 20px 0; }
            th, td { border: 1px solid #ccc; padding: 10px 12px; text-align: center; }
            th { background: #0078D7; color: white; }
            tr:nth-child(even) { background: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Halstead Operators and Operands Summary - app.py</h1>
        <table>
            <tr><th>Category</th><th>Symbol</th><th>Meaning</th><th>Count</th></tr>
    """
    for category, info in metrics.items():
        html += f"<tr><td>{category}</td><td>{info['symbol']}</td><td>{info['meaning']}</td><td>{info['count']}</td></tr>"

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Halstead summary table generated: {output_file}")


if __name__ == "__main__":
    filepath = "app.py"
    metrics = analyze_halstead(filepath)
    generate_html_table(metrics)
