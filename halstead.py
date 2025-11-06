import ast
import math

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

    η1 = len(set(operators))  # Distinct operators
    η2 = len(set(operands))   # Distinct operands
    N1 = len(operators)       # Total operators
    N2 = len(operands)        # Total operands

    return η1, η2, N1, N2


def compute_halstead_metrics(η1, η2, N1, N2):
    N = N1 + N2  # Program length
    η = η1 + η2  # Program vocabulary size
    V = N * math.log2(η) if η > 0 else 0  # Volume
    D = (η1 / 2) * (N2 / η2) if η2 > 0 else 0  # Difficulty
    E = D * V  # Effort
    T = E / 18  # Time in seconds
    B = V / 3000  # Estimated bugs

    return {
        "Program Length": {"formula": "N = N₁ + N₂", "value": round(N, 3), "interpretation": "Total number of operators and operands"},
        "Program Vocabulary": {"formula": "η = η₁ + η₂", "value": round(η, 3), "interpretation": "Unique operators and operands"},
        "Volume": {"formula": "V = N × log₂(η)", "value": round(V, 3), "interpretation": "Information content of the program"},
        "Difficulty": {"formula": "D = (η₁ / 2) × (N₂ / η₂)", "value": round(D, 3), "interpretation": "Program complexity measure"},
        "Effort": {"formula": "E = D × V", "value": round(E, 3), "interpretation": "Programming effort required"},
        "Time": {"formula": "T = E / 18", "value": round(T, 3), "interpretation": "Estimated development time (seconds)"},
        "Bugs": {"formula": "B = V / 3000", "value": round(B, 6), "interpretation": "Estimated number of bugs"}
    }


def generate_html_table(η1, η2, N1, N2, calc_metrics, output_file="halstead_full_report.html"):
    html = """
    <html>
    <head>
        <title>Halstead Metrics Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f7f9fc; margin: 20px; }}
            h1, h2 {{ color: #333; }}
            table {{ border-collapse: collapse; width: 80%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ccc; padding: 10px 12px; text-align: center; }}
            th {{ background: #0078D7; color: white; }}
            tr:nth-child(even) {{ background: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>Halstead Metrics Report - app.py</h1>
        <h2>1. Operators and Operands Summary</h2>
        <table>
            <tr><th>Category</th><th>Symbol</th><th>Meaning</th><th>Count</th></tr>
            <tr><td>Distinct Operators</td><td>η₁</td><td>Unique operators used in code</td><td>{η1}</td></tr>
            <tr><td>Distinct Operands</td><td>η₂</td><td>Unique operands used in code</td><td>{η2}</td></tr>
            <tr><td>Total Operators</td><td>N₁</td><td>Total occurrences of operators</td><td>{N1}</td></tr>
            <tr><td>Total Operands</td><td>N₂</td><td>Total occurrences of operands</td><td>{N2}</td></tr>
        </table>

        <h2>2. Derived Halstead Calculations</h2>
        <table>
            <tr><th>Metric</th><th>Formula</th><th>Value</th><th>Interpretation</th></tr>
    """.format(η1=η1, η2=η2, N1=N1, N2=N2)

    for metric, info in calc_metrics.items():
        html += f"<tr><td>{metric}</td><td>{info['formula']}</td><td>{info['value']}</td><td>{info['interpretation']}</td></tr>"

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Full Halstead report generated: {output_file}")

if __name__ == "__main__":
    filepath = "app.py"
    η1, η2, N1, N2 = analyze_halstead(filepath)
    calc_metrics = compute_halstead_metrics(η1, η2, N1, N2)
    generate_html_table(η1, η2, N1, N2, calc_metrics)
