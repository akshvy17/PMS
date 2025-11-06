import ast
import statistics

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
                        self.functions[self.current_func][var_name] = {"start": line, "end": line}
                    else:
                        self.functions[self.current_func][var_name]["end"] = line
        self.generic_visit(node)

    def visit_Name(self, node):
        if self.current_func and isinstance(node.ctx, ast.Load):
            var_name = node.id
            line = node.lineno
            if var_name in self.functions[self.current_func]:
                self.functions[self.current_func][var_name]["end"] = line
        self.generic_visit(node)


def analyze_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    analyzer = LiveVariableAnalyzer()
    analyzer.visit(tree)
    return analyzer.functions


def compute_live_metrics(results):
    total_modules = len(results)
    total_vars = 0
    spans = []

    for func, vars_data in results.items():
        total_vars += len(vars_data)
        for var, info in vars_data.items():
            span = info["end"] - info["start"]
            spans.append(span if span > 0 else 1)

    avg_span = round(statistics.mean(spans), 2) if spans else 0
    module_weakness = round(avg_span / total_vars, 3) if total_vars else 0
    program_weakness = round(module_weakness / total_modules, 3) if total_modules else 0

    return {
        "Total Modules": {
            "formula": "Count of all functions",
            "value": total_modules,
            "interpretation": "Number of independent modules/functions"
        },
        "Total Live Variables": {
            "formula": "Σ(variables in all modules)",
            "value": total_vars,
            "interpretation": "Number of unique variables across all functions"
        },
        "Average Span Size": {
            "formula": "Σ(LiveTo - LiveFrom) / Total Live Variables",
            "value": avg_span,
            "interpretation": "Average number of lines a variable remains live"
        },
        "Module Weakness": {
            "formula": "Average Span Size / Total Live Variables",
            "value": module_weakness,
            "interpretation": "Measures weakness in variable management within each module"
        },
        "Program Weakness": {
            "formula": "Module Weakness / Total Modules",
            "value": program_weakness,
            "interpretation": "Overall variable dependency and weakness across modules"
        }
    }


def generate_html(metrics, output_file="live_variable_metrics.html"):
    html = """
    <html>
    <head>
        <title>Live Variable Metrics Report</title>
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
        <h1>Live Variable Metrics Report - app.py</h1>
        <table>
            <tr><th>Metric</th><th>Formula</th><th>Value</th><th>Interpretation</th></tr>
    """
    for metric, info in metrics.items():
        html += f"<tr><td>{metric}</td><td>{info['formula']}</td><td>{info['value']}</td><td>{info['interpretation']}</td></tr>"

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Metrics Report generated: {output_file}")


if __name__ == "__main__":
    filepath = "app.py"
    results = analyze_file(filepath)
    metrics = compute_live_metrics(results)
    generate_html(metrics)
