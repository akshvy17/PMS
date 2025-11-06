import ast
from collections import defaultdict

class MPCAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.current_class = None
        self.current_method = None
        self.method_calls = defaultdict(lambda: defaultdict(set))  
        # {class_name: {method_name: set of external methods}}

    def visit_ClassDef(self, node):
        self.current_class = node.name
        self.generic_visit(node)
        self.current_class = None

    def visit_FunctionDef(self, node):
        if self.current_class:
            self.current_method = node.name
            self.generic_visit(node)
            self.current_method = None

    def visit_Call(self, node):
        if self.current_class and self.current_method:
            # Check if it is a method call on some object (external)
            if isinstance(node.func, ast.Attribute):
                # Example: obj.method()
                self.method_calls[self.current_class][self.current_method].add(
                    f"{ast.unparse(node.func)}"
                )
        self.generic_visit(node)

def generate_mpc_html(file_path, output_html="mpc_report.html"):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())

    analyzer = MPCAnalyzer()
    analyzer.visit(tree)

    html_content = """
    <html>
    <head>
        <title>MPC Coupling Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            table {{ border-collapse: collapse; width: 80%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h2>MPC Coupling Report for {filename}</h2>
        <table>
            <tr>
                <th>Class/Module</th>
                <th>Methods that call external methods</th>
                <th>Unique external methods called</th>
                <th>MPC Value</th>
            </tr>
    """.format(filename=file_path)

    total_mpc = 0
    for cls, methods in analyzer.method_calls.items():
        if not methods:
            html_content += f"<tr><td>{cls}</td><td>-</td><td>-</td><td>0</td></tr>"
            continue
        methods_list = []
        external_methods = set()
        for method_name, calls in methods.items():
            if calls:
                methods_list.append(method_name)
                external_methods.update(calls)
        mpc_value = len(external_methods)
        total_mpc += mpc_value
        html_content += f"<tr><td>{cls}</td><td>{', '.join(methods_list) if methods_list else '-'}</td><td>{', '.join(external_methods) if external_methods else '-'}</td><td>{mpc_value}</td></tr>"

    avg_mpc = total_mpc / len(analyzer.method_calls) if analyzer.method_calls else 0

    html_content += f"""
        </table>
        <h3>Average MPC per class: {avg_mpc:.2f}</h3>
    </body>
    </html>
    """

    with open(output_html, 'w') as f:
        f.write(html_content)

    print(f"HTML report generated: {output_html}")

# Usage
generate_mpc_html("app1.py")
