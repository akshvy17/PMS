import ast
from itertools import combinations

class LCOMAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.classes = {}  # {class_name: {'methods': {}, 'attributes': set()}}

    def visit_ClassDef(self, node):
        class_info = {'methods': {}, 'attributes': set()}
        for stmt in node.body:
            if isinstance(stmt, ast.FunctionDef):
                accessed_attrs = set()
                for subnode in ast.walk(stmt):
                    if isinstance(subnode, ast.Attribute) and isinstance(subnode.value, ast.Name) and subnode.value.id == 'self':
                        accessed_attrs.add(subnode.attr)
                class_info['methods'][stmt.name] = accessed_attrs
            elif isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        class_info['attributes'].add(target.id)
        self.classes[node.name] = class_info
        self.generic_visit(node)

def generate_lcom_html(file_path, output_html="lcom_report.html"):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())

    analyzer = LCOMAnalyzer()
    analyzer.visit(tree)

    html_content = """
    <html>
    <head>
        <title>LCOM Cohesion Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            table {{ border-collapse: collapse; width: 90%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h2>LCOM Cohesion Report for {filename}</h2>
        <table>
            <tr>
                <th>Class Name</th>
                <th>Pairs Checked</th>
                <th>P (no shared attribute)</th>
                <th>Q (shared attribute)</th>
                <th>LCOM</th>
                <th>Cohesion Level</th>
            </tr>
    """.format(filename=file_path)

    for cls, info in analyzer.classes.items():
        methods = list(info['methods'].keys())
        if len(methods) < 2:
            pairs_checked = 0
            P = 0
            Q = 0
            lcom_value = 0
            cohesion = "High"
        else:
            pairs = list(combinations(methods, 2))
            pairs_checked = len(pairs)
            P = 0
            Q = 0
            for m1, m2 in pairs:
                if info['methods'][m1].isdisjoint(info['methods'][m2]):
                    P += 1
                else:
                    Q += 1
            lcom_value = max(P - Q, 0)
            cohesion = "Low" if lcom_value > 0 else "High"

        html_content += f"<tr><td>{cls}</td><td>{pairs_checked}</td><td>{P}</td><td>{Q}</td><td>{lcom_value}</td><td>{cohesion}</td></tr>"

    html_content += """
        </table>
    </body>
    </html>
    """

    with open(output_html, 'w') as f:
        f.write(html_content)

    print(f"LCOM HTML report generated: {output_html}")

# Usage
generate_lcom_html("app1.py")
