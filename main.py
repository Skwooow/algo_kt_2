from collections import defaultdict, deque
from typing import List, Set, Dict, Optional, Tuple
import graphviz


class DependencyGraph:
    def __init__(self):
        self.graph = defaultdict(list)  # from -> [to]
        self.vertices = set()

    def add_component(self, name: str):
        self.vertices.add(name)

    def add_dependency(self, from_comp: str, to_comp: str):
        self.add_component(from_comp)
        self.add_component(to_comp)
        self.graph[from_comp].append(to_comp)

    def _dfs_visit(self, node: str, visited: Set[str], rec_stack: Set[str]) -> bool:
        visited.add(node)
        rec_stack.add(node)

        for neighbor in self.graph[node]:
            if neighbor not in visited:
                if self._dfs_visit(neighbor, visited, rec_stack):
                    return True
            elif neighbor in rec_stack:
                return True  # цикл найден

        rec_stack.remove(node)
        return False

    def is_acyclic(self) -> bool:
        visited = set()
        rec_stack = set()

        for node in self.vertices:
            if node not in visited:
                if self._dfs_visit(node, visited, rec_stack):
                    return False
        return True

    def get_topological_order(self) -> Optional[List[str]]:
        if not self.is_acyclic():
            return None

        in_degree = {v: 0 for v in self.vertices}
        for u in self.vertices:
            for v in self.graph[u]:
                in_degree[v] += 1

        queue = deque([v for v in self.vertices if in_degree[v] == 0])
        topo_order = []

        while queue:
            u = queue.popleft()
            topo_order.append(u)
            for v in self.graph[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        return topo_order


class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self._dfs_cache = {}

    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        if start not in self.graph.vertices:
            return []

        visited = set()
        levels = []
        queue = deque([(start, 0)])

        while queue:
            node, level = queue.popleft()
            if level >= len(levels):
                levels.append([])

            for dep in self.graph.graph[node]:
                if dep not in visited:
                    visited.add(dep)
                    levels[level].append(dep)
                    queue.append((dep, level + 1))

        return [level for level in levels if level]

    def find_dependencies_dfs(self, start: str) -> Set[str]:
        if start in self._dfs_cache:
            return self._dfs_cache[start].copy()

        visited = set()
        stack = [start]

        while stack:
            node = stack.pop()
            for dep in self.graph.graph[node]:
                if dep not in visited:
                    visited.add(dep)
                    stack.append(dep)

        self._dfs_cache[start] = visited.copy()
        return visited

    def visualize(self, filename: str = "dependency_graph"):
        dot = graphviz.Digraph(comment='Dependency Graph')
        for node in self.graph.vertices:
            dot.node(node)
        for u in self.graph.vertices:
            for v in self.graph.graph[u]:
                dot.edge(u, v)  # u зависит от v → u -> v
        dot.render(filename, format='png', cleanup=True)
        print(f"Граф сохранён как {filename}.png")

# граф
g = DependencyGraph()

g.add_dependency("A", "B")
g.add_dependency("A", "C")
g.add_dependency("B", "D")
g.add_dependency("C", "D")
g.add_dependency("C", "E")
g.add_dependency("E", "B")

print("циклов нет?", g.is_acyclic())

g2 = DependencyGraph()
g2.add_dependency("A", "B")
g2.add_dependency("A", "C")
g2.add_dependency("B", "D")
g2.add_dependency("C", "D")
g2.add_dependency("C", "E")

print("циклов нет?", g2.is_acyclic())
print("Порядок:", g2.get_topological_order())
# ['A', 'C', 'B', 'E', 'D']

analyzer = DependencyAnalyzer(g2)
print("BFS для 'A':", analyzer.find_dependencies_bfs("A"))
# [['B', 'C'], ['D', 'E']]

print("для 'A':", analyzer.find_dependencies_dfs("A"))
# {'B', 'C', 'D', 'E'}

analyzer.visualize("my_deps")
