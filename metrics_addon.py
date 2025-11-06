from PMS.metrics_addon import compute_advanced_metrics

# metrics_addon.py
import os
import ast
import networkx as nx

# --- Helper function to extract classes and methods ---
class Analyzer(ast.NodeVisitor):
    def __init__(self):
        self.class_methods = {}
        self.calls = []
        self.current_class = None

    def visit_ClassDef(self, node):
        self.current_class = node.name
        self.class_methods[self.current_class] = []
        self.generic_visit(node)
        self.current_class = None

    def visit_FunctionDef(self, node):
        if self.current_class:
            self.class_methods[self.current_class].append(node.name)
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute):
            self.calls.append((node.func.value.id if isinstance(node.func.value, ast.Name) else None, node.func.attr))
        self.generic_visit(node)

# --- Metric Calculations ---
def calculate_coupling(project_path):
    graph = nx.DiGraph()
    analyzer = Analyzer()

    for root, _, files in os.walk(project_path):
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(root, f)
                with open(path, "r", encoding="utf-8") as src:
                    try:
                        tree = ast.parse(src.read())
                        analyzer.visit(tree)
                    except Exception:
                        continue

    for src, dst in analyzer.calls:
        if src and dst:
            graph.add_edge(src, dst)

    cbo = len(graph.edges())
    return cbo

def calculate_rfc(project_path):
    rfc = 0
    analyzer = Analyzer()
    for root, _, files in os.walk(project_path):
        for f in files:
            if f.endswith(".py"):
                with open(os.path.join(root, f), "r", encoding="utf-8") as src:
                    try:
                        tree = ast.parse(src.read())
                        analyzer.visit(tree)
                        rfc += len(analyzer.calls)
                    except Exception:
                        continue
    return rfc

def calculate_lcom(project_path):
    lcom_values = []
    for root, _, files in os.walk(project_path):
        for f in files:
            if f.endswith(".py"):
                with open(os.path.join(root, f), "r", encoding="utf-8") as src:
                    try:
                        tree = ast.parse(src.read())
                    except Exception:
                        continue
                    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
                    for c in classes:
                        attrs = set()
                        methods = []
                        for node in c.body:
                            if isinstance(node, ast.FunctionDef):
                                method_attrs = set()
                                for subnode in ast.walk(node):
                                    if isinstance(subnode, ast.Attribute) and isinstance(subnode.value, ast.Name) and subnode.value.id == "self":
                                        method_attrs.add(subnode.attr)
                                methods.append(method_attrs)
                                attrs.update(method_attrs)
                        if len(methods) > 1:
                            non_shared = 0
                            total_pairs = 0
                            for i in range(len(methods)):
                                for j in range(i + 1, len(methods)):
                                    total_pairs += 1
                                    if methods[i].isdisjoint(methods[j]):
                                        non_shared += 1
                            lcom_values.append(non_shared / total_pairs if total_pairs else 0)
    return sum(lcom_values) / len(lcom_values) if lcom_values else 0

def calculate_icn(project_path):
    return len([f for f in os.listdir(project_path) if f.endswith(".py")]) * 2  # simplified info flow estimate

def compute_advanced_metrics(project_path="."):
    return {
        "CBO": calculate_coupling(project_path),
        "RFC": calculate_rfc(project_path),
        "LCOM": calculate_lcom(project_path),
        "ICN": calculate_icn(project_path),
    }

if __name__ == "__main__":
    metrics = compute_advanced_metrics(".")
    for k, v in metrics.items():
        print(f"{k}: {v}")