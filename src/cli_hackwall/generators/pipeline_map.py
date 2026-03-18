"""Pipeline network map — subway-style oil & gas pipeline display."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum

from rich.text import Text

from cli_hackwall.data.pipeline_data import (
    random_basin,
    random_line_name,
    random_operator,
    random_station,
    random_terminal,
    random_well,
)
from cli_hackwall.generators.base import register

LINE_COLORS = ["red", "green", "blue", "yellow", "cyan", "magenta"]

H_CHEVRONS = [">>>", ">> ", "> >", " >>"]
V_CHEVRONS_DOWN = ["v", "v", ".", ":"]
H_CHEVRONS_REV = ["<<<", "<< ", "< <", " <<"]
V_CHEVRONS_UP = ["^", "^", "'", ":"]


class NodeType(Enum):
    WELL = "well"
    GATHERING = "gathering"
    PUMP = "pump"
    HUB = "hub"
    TERMINAL = "terminal"


NODE_SYMBOLS: dict[NodeType, tuple[str, str]] = {
    NodeType.WELL: ("o", "dim white"),
    NodeType.GATHERING: ("#", "bold green"),
    NodeType.PUMP: ("*", "bold bright_white"),
    NodeType.HUB: ("@", "bold white"),
    NodeType.TERMINAL: ("[T]", "bold reverse"),
}


@dataclass
class Node:
    x: int
    y: int
    node_type: NodeType
    name: str
    line_indices: list[int] = field(default_factory=list)


@dataclass
class Segment:
    """A horizontal or vertical pipe segment between two nodes."""

    x1: int
    y1: int
    x2: int
    y2: int
    line_idx: int


@dataclass
class PipelineLine:
    name: str
    color: str
    nodes: list[int]  # indices into the network node list
    segments: list[Segment] = field(default_factory=list)


@register
class PipelineMapGenerator:
    """Fixed-frame pipeline network map with animated flow."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._basin = random_basin()
        self._operator = random_operator()
        self._nodes: list[Node] = []
        self._lines: list[PipelineLine] = []
        self._throughput = random.randint(80, 250)
        self._pressure = random.randint(800, 1500)
        self._last_w = 0
        self._last_h = 0
        self._needs_rebuild = True

    def next_line(self) -> Text:
        return Text("Pipeline Map — use render_frame()", style="dim")

    def render_frame(self, width: int, height: int) -> list[Text]:
        if width != self._last_w or height != self._last_h:
            self._last_w = width
            self._last_h = height
            self._needs_rebuild = True

        if self._needs_rebuild:
            self._generate_network(width, height)
            self._needs_rebuild = False

        self._tick += 1

        # Occasional stat jitter
        if self._tick % 8 == 0:
            self._throughput = max(40, self._throughput + random.randint(-5, 5))
            self._pressure = max(400, self._pressure + random.randint(-10, 10))

        canvas = self._make_canvas(width, height)
        return canvas

    def _generate_network(self, width: int, height: int) -> None:
        """Build random pipeline topology sized to panel."""
        self._nodes.clear()
        self._lines.clear()

        inner_w = max(20, width - 4)
        inner_h = max(8, height - 6)

        num_lines = random.randint(2, min(4, len(LINE_COLORS)))
        colors = random.sample(LINE_COLORS, num_lines)

        # Generate grid of possible node positions
        cols = min(6, inner_w // 8)
        rows = min(4, inner_h // 4)
        if cols < 2:
            cols = 2
        if rows < 2:
            rows = 2

        grid_x = [2 + int(c * (inner_w - 4) / max(1, cols - 1)) for c in range(cols)]
        grid_y = [3 + int(r * (inner_h - 2) / max(1, rows - 1)) for r in range(rows)]

        # Place nodes on grid
        used_positions: set[tuple[int, int]] = set()
        all_positions = [(gx, gy) for gx in grid_x for gy in grid_y]
        random.shuffle(all_positions)

        # Each line: a path of 3-5 nodes
        for li in range(num_lines):
            node_count = random.randint(3, max(3, min(5, len(all_positions) // num_lines + 1)))
            line_node_indices: list[int] = []

            # Try to reuse a hub from existing lines as junction
            junction_idx: int | None = None
            if li > 0 and self._nodes and random.random() < 0.6:
                candidates = [
                    i for i, n in enumerate(self._nodes)
                    if (n.x, n.y) not in used_positions or n.node_type == NodeType.HUB
                ]
                if candidates:
                    junction_idx = random.choice(candidates)
                    self._nodes[junction_idx].node_type = NodeType.HUB
                    self._nodes[junction_idx].line_indices.append(li)
                    line_node_indices.append(junction_idx)
                    node_count -= 1

            for ni in range(node_count):
                if not all_positions:
                    break
                pos = all_positions.pop()
                while pos in used_positions and all_positions:
                    pos = all_positions.pop()
                used_positions.add(pos)

                # Assign node type based on position in line
                if ni == 0 and junction_idx is None:
                    ntype = NodeType.WELL
                elif ni == node_count - 1:
                    ntype = random.choice([NodeType.TERMINAL, NodeType.GATHERING])
                else:
                    ntype = random.choice(
                        [NodeType.PUMP, NodeType.GATHERING, NodeType.HUB]
                    )

                name = self._name_for_type(ntype)
                node = Node(
                    x=pos[0], y=pos[1], node_type=ntype,
                    name=name, line_indices=[li],
                )
                self._nodes.append(node)
                line_node_indices.append(len(self._nodes) - 1)

            # Sort nodes left-to-right for cleaner routing
            line_node_indices.sort(key=lambda i: (self._nodes[i].x, self._nodes[i].y))

            # Build segments
            segments: list[Segment] = []
            for si in range(len(line_node_indices) - 1):
                n1 = self._nodes[line_node_indices[si]]
                n2 = self._nodes[line_node_indices[si + 1]]
                segments.append(Segment(n1.x, n1.y, n2.x, n2.y, li))

            self._lines.append(PipelineLine(
                name=random_line_name(),
                color=colors[li],
                nodes=line_node_indices,
                segments=segments,
            ))

    @staticmethod
    def _name_for_type(ntype: NodeType) -> str:
        if ntype == NodeType.WELL:
            return random_well()
        if ntype == NodeType.TERMINAL:
            return random_terminal()
        return random_station()

    def _make_canvas(self, width: int, height: int) -> list[Text]:
        """Render the full frame."""
        # Build a character grid
        grid: list[list[tuple[str, str]]] = [
            [(" ", "")] * width for _ in range(height)
        ]

        # Draw pipe segments
        for pl in self._lines:
            for seg in pl.segments:
                self._draw_segment(grid, seg, pl.color, width, height)

        # Draw nodes on top
        for node in self._nodes:
            self._draw_node(grid, node, width, height)

        # Convert grid to Text lines
        lines: list[Text] = []

        # Header
        header = Text()
        header.append(f" {self._basin}", style="bold bright_white")
        stats = f"  {self._throughput} MBPD  {self._pressure} PSI"
        if len(self._basin) + len(stats) + 2 < width:
            header.append(stats, style="dim cyan")
        lines.append(header)

        op_line = Text()
        op_line.append(f" {self._operator}", style="dim yellow")
        lines.append(op_line)

        # Body from grid
        start_row = 2
        end_row = min(height - 1, len(grid))
        for r in range(start_row, end_row):
            text = Text()
            for c in range(min(width, len(grid[r]))):
                ch, style = grid[r][c]
                text.append(ch, style=style)
            lines.append(text)

        # Footer / legend
        while len(lines) < height - 1:
            lines.append(Text())
        legend = Text()
        legend.append(" ", style="")
        for pl in self._lines:
            legend.append(f" {pl.name}", style=f"bold {pl.color}")
        if len(lines) < height:
            lines.append(legend)

        return lines[:height]

    def _draw_segment(
        self, grid: list[list[tuple[str, str]]],
        seg: Segment, color: str,
        width: int, height: int,
    ) -> None:
        """Draw a pipe segment with animated flow chevrons."""
        x1, y1, x2, y2 = seg.x1, seg.y1, seg.x2, seg.y2

        # Clamp
        x1 = max(0, min(x1, width - 1))
        x2 = max(0, min(x2, width - 1))
        y1 = max(0, min(y1, height - 1))
        y2 = max(0, min(y2, height - 1))

        style = color
        flow_style = f"bold {color}"

        # Draw horizontal segment first, then vertical (L-shaped routing)
        # Horizontal part
        if x1 != x2:
            sx, ex = (x1, x2) if x1 < x2 else (x2, x1)
            for x in range(sx, ex + 1):
                if 0 <= x < width and 0 <= y1 < height:
                    # Flow animation
                    offset = (x + self._tick) % 4
                    if offset == 0:
                        ch = ">"
                        grid[y1][x] = (ch, flow_style)
                    else:
                        grid[y1][x] = ("\u2550", style)  # ═

        # Vertical part
        if y1 != y2:
            sy, ey = (y1, y2) if y1 < y2 else (y2, y1)
            mid_x = x2
            for y in range(sy, ey + 1):
                if 0 <= mid_x < width and 0 <= y < height:
                    offset = (y + self._tick) % 4
                    if offset == 0:
                        ch = "v" if y1 < y2 else "^"
                        grid[y][mid_x] = (ch, flow_style)
                    else:
                        grid[y][mid_x] = ("\u2551", style)  # ║

            # Corner piece
            if x1 != x2 and 0 <= x2 < width and 0 <= y1 < height:
                grid[y1][x2] = ("\u256c", style)  # ╬

    def _draw_node(
        self, grid: list[list[tuple[str, str]]],
        node: Node, width: int, height: int,
    ) -> None:
        """Draw a node symbol and label."""
        x, y = node.x, node.y
        if y < 0 or y >= height or x < 0 or x >= width:
            return

        symbol, style = NODE_SYMBOLS[node.node_type]

        # Flash effect for certain nodes
        if self._tick % 12 < 2 and node.node_type == NodeType.PUMP:
            style = "bold bright_yellow on red"

        # Draw symbol
        for i, ch in enumerate(symbol):
            cx = x + i
            if 0 <= cx < width:
                grid[y][cx] = (ch, style)

        # Draw label
        label = node.name
        lx = x - len(label) // 2
        ly = y - 1 if y > 2 else y + 1
        if 0 <= ly < height:
            for i, ch in enumerate(label):
                cx = lx + i
                if 0 <= cx < width:
                    grid[ly][cx] = (ch, "dim white")
