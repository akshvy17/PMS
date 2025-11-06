import ast

class ICHAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.classes = {}  # {class_name: {'methods': {}, 'calls': {method: list of called methods}}}

    def visit_ClassDef(self, node):
        class_info = {'methods': {}, 'calls': {}}
        for stmt in node.body:
            if isinstance(stmt, ast.FunctionDef):
                # store number of parameters for each method
                class_info['methods'][stmt.name] = len(stmt.args.args) - 1  # subtract 'self'
                # find calls inside this method
                calls = []
                for subnode in ast.walk(stmt):
                    if isinstance(subnode, ast.Call) and isinstance(subnode.func, ast.Attribute):
                        if isinstance(subnode.func.value, ast.Name) and subnode.func.value.id == 'self':
                            calls.append(subnode.func.attr)
                class_info['calls'][stmt.name] = calls
        self.classes[node.name] = class_info
        self.generic_visit(node)

def generate_ich_report(file_path, output_html="ich_report.html"):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())

    analyzer = ICHAnalyzer()
    analyzer.visit(tree)

    html_content = """
<html>
<head>
    <title>ICH Cohesion Report</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        table { border-collapse: collapse; width: 90%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>Internal Cohesion (ICH) Report</h1>
    <table>
        <tr>
            <th>Class</th>
            <th>Internal Invocations (count)</th>
            <th>Avg Parameters of Invoked Methods</th>
            <th>ICH Calculations</th>
            <th>ICH Value</th>
        </tr>
"""

    for cls, info in analyzer.classes.items():
        total_invocations = 0
        total_params = 0
        ich_calc_terms = []

        for caller, callees in info['calls'].items():
            for callee in callees:
                if callee in info['methods']:  # only consider internal calls
                    params = info['methods'][callee]
                    ich_calc_terms.append(f"1*{params}")
                    total_invocations += 1
                    total_params += params

        avg_params = total_params / total_invocations if total_invocations else 0
        ich_value = sum([info['methods'][callee] for caller, callees in info['calls'].items() for callee in callees if callee in info['methods']])

        html_content += f"""
        <tr>
            <td>{cls}</td>
            <td>{total_invocations}</td>
            <td>{avg_params:.2f}</td>
            <td>{' + '.join(ich_calc_terms) if ich_calc_terms else '0'}</td>
            <td>{ich_value}</td>
        </tr>
        """

    html_content += """
    </table>
</body>
</html>
"""

    with open(output_html, 'w') as f:
        f.write(html_content)

    print(f"ICH HTML report generated: {output_html}")

# Usage
generate_ich_report("app1.py")
