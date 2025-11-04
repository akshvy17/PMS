import os
import ast
import subprocess
from radon.complexity import cc_visit
from radon.metrics import mi_visit
from radon.raw import analyze

# ===================================================
# Basic File Metrics
# ===================================================
def analyze_python_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    raw_metrics = analyze(source)
    complexity = cc_visit(source)
    mi = mi_visit(source, True)

    avg_complexity = (
        sum([c.complexity for c in complexity]) / len(complexity)
        if complexity
        else 0
    )

    return {
        "loc": raw_metrics.loc,
        "lloc": raw_metrics.lloc,
        "comments": raw_metrics.comments,
        "complexity": avg_complexity,
        "maintainability_index": mi,
    }

# ===================================================
# Parse AST for Coupling & Cohesion
# ===================================================
class ModuleAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.imports = set()
        self.class_methods = {}
        self.func_calls = 0

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.add(alias.name.split(".")[0])
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            self.imports.add(node.module.split(".")[0])
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
        self.class_methods[node.name] = methods
        self.generic_visit(node)

    def visit_Call(self, node):
        self.func_calls += 1
        self.generic_visit(node)

# ===================================================
# Advanced Coupling & Cohesion Metrics
# ===================================================
def compute_advanced_metrics(root_dir="."):
    module_imports = {}
    total_calls = 0
    total_classes = 0
    total_methods = 0

    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith(".py") and "venv" not in root and "site-packages" not in root:
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        tree = ast.parse(f.read(), filename=path)
                    analyzer = ModuleAnalyzer()
                    analyzer.visit(tree)

                    module_imports[file] = analyzer.imports
                    total_calls += analyzer.func_calls
                    total_classes += len(analyzer.class_methods)
                    total_methods += sum(len(m) for m in analyzer.class_methods.values())
                except Exception:
                    continue

    # --- Coupling (unique imports across modules)
    total_imports = sum(len(v) for v in module_imports.values())
    unique_imports = len(set.union(*module_imports.values())) if module_imports else 1
    cbo = total_imports / max(1, len(module_imports))
    rfc = total_calls / max(1, len(module_imports))

    # --- Cohesion (methods per class and dispersion)
    avg_methods = total_methods / max(1, total_classes)
    lcom = max(0, (1 - (avg_methods / 10)))  # heuristic: more methods => better cohesion
    icn = (rfc + cbo) / max(1, total_classes + total_methods)

    return {
        "Coupling Between Objects (CBO)": round(cbo, 2),
        "Lack of Cohesion of Methods (LCOM)": round(lcom, 2),
        "Response For Class (RFC)": round(rfc, 2),
        "Information Flow (ICN)": round(icn, 2),
    }

# ===================================================
# HTML Report
# ===================================================
def generate_html_report(metrics_dict, advanced_metrics):
    html = """
    <html>
    <head>
      <title>Python Metrics Report</title>
      <style>
        body { font-family: Arial; margin: 40px; background: #fafafa; }
        table { border-collapse: collapse; width: 80%; margin-bottom: 40px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: center; }
        th { background-color: #333; color: white; }
        h1, h2 { color: #333; }
      </style>
    </head>
    <body>
      <h1>Python Metrics Report</h1>
      <table>
        <tr>
          <th>File</th><th>LOC</th><th>LLOC</th><th>Comments</th>
          <th>Avg. Complexity</th><th>Maintainability Index</th>
        </tr>
    """

    for file, m in metrics_dict.items():
        html += f"""
        <tr>
          <td>{file}</td>
          <td>{m['loc']}</td>
          <td>{m['lloc']}</td>
          <td>{m['comments']}</td>
          <td>{m['complexity']:.2f}</td>
          <td>{m['maintainability_index']:.2f}</td>
        </tr>
        """

    html += "</table><h2>Advanced Coupling & Cohesion Metrics</h2><table><tr><th>Metric</th><th>Value</th></tr>"

    for k, v in advanced_metrics.items():
        html += f"<tr><td>{k}</td><td>{v:.2f}</td></tr>"

    html += "</table></body></html>"
    return html

# ===================================================
# Main
# ===================================================
def main():
    print("🔍 Analyzing project...")

    metrics_dict = {}
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".py") and "venv" not in root and "site-packages" not in root:
                path = os.path.join(root, file)
                metrics_dict[path] = analyze_python_file(path)

    print("⚙️ Computing advanced metrics...")
    advanced_metrics = compute_advanced_metrics(".")

    os.makedirs("report", exist_ok=True)
    with open("report/index.html", "w", encoding="utf-8") as f:
        f.write(generate_html_report(metrics_dict, advanced_metrics))

    print(" Report generated successfully: report/index.html")

if __name__ == "__main__":
    main()