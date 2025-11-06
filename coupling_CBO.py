import ast
import networkx as nx
import os

class CouplingAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.class_names = set()
        self.calls = []

    def visit_ClassDef(self, node):
        self.class_names.add(node.name)
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute):
            caller = getattr(node.func.value, "id", None)
            callee = node.func.attr
            if caller and callee:
                self.calls.append((caller, callee))
        elif isinstance(node.func, ast.Name):
            self.calls.append((None, node.func.id))
        self.generic_visit(node)


def calculate_cbo(filename):
    analyzer = CouplingAnalyzer()
    graph = nx.DiGraph()

    try:
        with open(filename, "r", encoding="utf-8") as src:
            tree = ast.parse(src.read())
            analyzer.visit(tree)
    except (SyntaxError, UnicodeDecodeError, FileNotFoundError) as e:
        print(f"⚠️ Error reading {filename}: {e}")
        return {}

    for src, dst in analyzer.calls:
        if src and dst:
            graph.add_edge(src, dst)

    cbo_values = {node: len(list(graph.successors(node))) for node in graph.nodes}
    return cbo_values


def generate_html_cbo_report(cbo_values, output_file="coupling_report.html"):
    avg_cbo = sum(cbo_values.values()) / len(cbo_values) if cbo_values else 0

    html = """
    <html>
    <head>
        <title>CBO (Coupling Between Objects) Report</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f7f9fc; margin: 20px; }
            h1, h2 { color: #333; }
            table { border-collapse: collapse; width: 70%; margin: 20px 0; }
            th, td { border: 1px solid #ccc; padding: 10px 12px; text-align: center; }
            th { background: #0078D7; color: white; }
            tr:nth-child(even) { background: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Coupling Metrics (CBO) Report</h1>
        <table>
            <tr><th>Class / Module</th><th>Coupled To (Count)</th><th>CBO Value</th></tr>
    """

    if cbo_values:
        for cls, cbo in cbo_values.items():
            html += f"<tr><td>{cls}</td><td>{cbo}</td><td>{cbo}</td></tr>"
    else:
        html += "<tr><td colspan='3'>No classes or coupling found.</td></tr>"

    html += f"""
        </table>
        <h2>Average CBO per Class: {round(avg_cbo, 3)}</h2>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ CBO report generated: {output_file}")


if __name__ == "__main__":
    # 👇 Update file name here
    filename = os.path.join(os.getcwd(), "app1.py")

    cbo_values = calculate_cbo(filename)
    generate_html_cbo_report(cbo_values)
