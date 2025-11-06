import ast

def analyze_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())

    calls = {}
    defined = set()

    class CallVisitor(ast.NodeVisitor):
        def __init__(self, current_func):
            self.current_func = current_func
            self.calls_in_func = set()

        def visit_Call(self, node):
            if isinstance(node.func, ast.Name):
                self.calls_in_func.add(node.func.id)
            self.generic_visit(node)

    class FuncVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            defined.add(node.name)
            cv = CallVisitor(node.name)
            cv.visit(node)
            calls[node.name] = cv.calls_in_func
            self.generic_visit(node)

    FuncVisitor().visit(tree)

    # --- Compute Fan-In and Fan-Out ---
    fan_in = {f: 0 for f in defined}
    fan_out = {f: len(calls[f]) for f in defined}

    for f, called in calls.items():
        for c in called:
            if c in fan_in:
                fan_in[c] += 1

    # --- Compute IF Index ---
    result = []
    for f in defined:
        fi = fan_in[f]
        fo = fan_out[f]
        if_index = (fi * fo) ** 2
        result.append((f, fi, fo, if_index))

    return result


def generate_html(result, output_file="if_report.html"):
    html = """
    <html>
    <head>
        <title>Information Flow (IF) Report</title>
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
        <h1>Information Flow (IF) Report - app.py</h1>
        <table>
            <tr><th>Function</th><th>Fan-In</th><th>Fan-Out</th><th>IF = (FanIn × FanOut)²</th></tr>
    """
    for func, fi, fo, if_index in result:
        html += f"<tr><td>{func}</td><td>{fi}</td><td>{fo}</td><td>{if_index}</td></tr>"

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Report generated successfully: {output_file}")


if __name__ == "__main__":
    result = analyze_file("app.py")  # ← only analyze this file
    generate_html(result)
