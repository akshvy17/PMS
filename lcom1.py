import ast

class NormalizedLCOMAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.classes = {}  # {class_name: {'methods': {}, 'attributes': set()}}

    def visit_ClassDef(self, node):
        class_info = {'methods': {}, 'attributes': set()}
        for stmt in node.body:
            # Collect methods and attributes accessed
            if isinstance(stmt, ast.FunctionDef):
                accessed_attrs = set()
                for subnode in ast.walk(stmt):
                    if isinstance(subnode, ast.Attribute) and isinstance(subnode.value, ast.Name) and subnode.value.id == 'self':
                        accessed_attrs.add(subnode.attr)
                class_info['methods'][stmt.name] = accessed_attrs
            elif isinstance(stmt, ast.Assign):
                # Class-level attributes
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        class_info['attributes'].add(target.id)
        self.classes[node.name] = class_info
        self.generic_visit(node)

def generate_normalized_lcom_report(file_path, output_html="lcom_report.html"):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())

    analyzer = NormalizedLCOMAnalyzer()
    analyzer.visit(tree)

    html_content = """
<html>
<head>
    <title>Normalized LCOM1 Detailed Report</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        h2 { color: #2E8B57; }
        pre { background-color: #f4f4f4; padding: 10px; border-radius: 5px; }
    </style>
</head>
<body>
    <h1>Normalized LCOM1 Detailed Report</h1>
"""

    for cls, info in analyzer.classes.items():
        methods = info['methods']
        attrs = info['attributes']
        N = len(methods)
        m = len(attrs)

        html_content += f"<h2>Class: {cls}</h2>"
        html_content += f"<p>Number of methods (N): {N}</p>"
        html_content += f"<p>Number of attributes (m): {m}</p>"

        if N == 0 or m == 0:
            html_content += "<p>No methods or attributes, LCOM1 = 0 (High Cohesion)</p><hr>"
            continue

        html_content += "<p>Attributes:</p><pre>"
        for attr in attrs:
            html_content += f"{attr}\n"
        html_content += "</pre>"

        html_content += "<p>Methods and accessed attributes:</p><pre>"
        for method_name, accessed in methods.items():
            html_content += f"{method_name}: {', '.join(accessed) if accessed else 'None'}\n"
        html_content += "</pre>"

        # Compute U(d) for each attribute
        U_d_values = {}
        for attr in attrs:
            count = sum(1 for accessed in methods.values() if attr in accessed)
            U_d_values[attr] = count

        html_content += "<p>Number of methods using each attribute (U(d)):</p><pre>"
        for attr, count in U_d_values.items():
            html_content += f"{attr}: {count}\n"
        html_content += "</pre>"

        # Compute normalized LCOM1
        lcom_terms = {}
        for attr, Ud in U_d_values.items():
            if m == 1:
                term = 0  # avoid division by zero
            else:
                term = (Ud - m) / (1 - m)
            lcom_terms[attr] = term

        LCOM1 = sum(lcom_terms.values()) / N
        cohesion = "High" if LCOM1 < 0.5 else "Low"

        html_content += "<p>Step-by-step LCOM1 calculation per attribute:</p><pre>"
        for attr, term in lcom_terms.items():
            html_content += f"({U_d_values[attr]} - {m}) / (1 - {m}) = {term:.2f}\n"
        html_content += f"Sum of terms: {sum(lcom_terms.values()):.2f}\n"
        html_content += f"Divide by number of methods N={N} → LCOM1 = {LCOM1:.2f}</pre>"
        html_content += f"<p>Cohesion Level: <b>{cohesion}</b></p><hr>"

    html_content += "</body></html>"

    with open(output_html, 'w') as f:
        f.write(html_content)

    print(f"Detailed LCOM1 HTML report generated: {output_html}")

# ------------------ Usage ------------------
generate_normalized_lcom_report("app1.py")
