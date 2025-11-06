import ast
from collections import defaultdict

class DACAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.class_attrs = defaultdict(set)
        self.current_class = None

    def visit_ClassDef(self, node):
        self.current_class = node.name
        self.generic_visit(node)
        self.current_class = None

    def visit_Assign(self, node):
        if self.current_class:
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name):
                self.class_attrs[self.current_class].add(node.value.func.id)
        self.generic_visit(node)

def generate_html_report(file_path, output_html="dac_report.html"):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())

    analyzer = DACAnalyzer()
    analyzer.visit(tree)

    total_dac = sum(len(adts) for adts in analyzer.class_attrs.values())
    avg_dac = total_dac / len(analyzer.class_attrs) if analyzer.class_attrs else 0

    html_content = """
    <html>
    <head>
        <title>DAC Coupling Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            table {{ border-collapse: collapse; width: 60%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h2>DAC Coupling Report for {filename}</h2>
        <table>
            <tr>
                <th>Conceptual Class</th>
                <th>ADT Used</th>
                <th>DAC Value</th>
            </tr>
    """.format(filename=file_path)

    for cls, adts in analyzer.class_attrs.items():
        adts_str = ", ".join(adts) if adts else "-"
        dac_value = len(adts)
        html_content += f"<tr><td>{cls}</td><td>{adts_str}</td><td>{dac_value}</td></tr>"

    html_content += f"""
        </table>
        <h3>Average DAC per class: {avg_dac:.2f}</h3>
    </body>
    </html>
    """

    with open(output_html, 'w') as f:
        f.write(html_content)
    
    print(f"HTML report generated: {output_html}")

# Usage:
generate_html_report("app1.py")
