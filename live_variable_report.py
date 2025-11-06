import ast

class LiveVariableAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.functions = {}
        self.current_func = None

    def visit_FunctionDef(self, node):
        self.current_func = node.name
        self.functions[self.current_func] = {}
        self.generic_visit(node)
        self.current_func = None

    def visit_Assign(self, node):
        if self.current_func:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    var_name = target.id
                    line = node.lineno
                    if var_name not in self.functions[self.current_func]:
                        self.functions[self.current_func][var_name] = {
                            "start": line,
                            "end": line,
                            "count": 0
                        }
                    else:
                        self.functions[self.current_func][var_name]["end"] = line
        self.generic_visit(node)

    def visit_Name(self, node):
        if self.current_func and isinstance(node.ctx, ast.Load):
            var_name = node.id
            line = node.lineno
            if var_name in self.functions[self.current_func]:
                self.functions[self.current_func][var_name]["end"] = line
                self.functions[self.current_func][var_name]["count"] += 1
        self.generic_visit(node)


def analyze_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())

    analyzer = LiveVariableAnalyzer()
    analyzer.visit(tree)
    return analyzer.functions


def generate_html(results, output_file="live_variables.html"):
    html = """
    <html>
    <head>
        <title>Live Variable Analysis Report</title>
        <style>
            body { font-family: Arial, sans-serif; background: #fafafa; margin: 20px; }
            h1 { color: #333; }
            table { border-collapse: collapse; width: 80%; margin: 20px 0; }
            th, td { border: 1px solid #ccc; padding: 8px 12px; text-align: center; }
            th { background: #0078D7; color: white; }
            tr:nth-child(even) { background: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Live Variable Analysis Report - app.py</h1>
        <table>
            <tr><th>Function</th><th>Variable</th><th>Live From (Line)</th><th>Live To (Line)</th><th>Count</th></tr>
    """

    for func, vars_data in results.items():
        for var, info in vars_data.items():
            html += f"<tr><td>{func}</td><td>{var}</td><td>{info['start']}</td><td>{info['end']}</td><td>{info['count']}</td></tr>"

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Live Variable Report generated: {output_file}")


if __name__ == "__main__":
    filepath = "app.py"  # ← your target file
    results = analyze_file(filepath)
    generate_html(results)
