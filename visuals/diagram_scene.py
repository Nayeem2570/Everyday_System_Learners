import json
import os
from manim import (
    BLUE,
    DOWN,
    GREEN,
    ORANGE,
    RED,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    Arrow,
    FadeIn,
    Indicate,
    RoundedRectangle,
    Scene,
    Text,
    VGroup,
    Write,
)


class SystemDiagramScene(Scene):
    def construct(self):
        self.camera.background_color = "#0f172a"

        episode_path = os.environ.get("EPISODE_JSON", "examples/01-circuit-breaker/episode.json")
        scene_idx = int(os.environ.get("SCENE_INDEX", "0"))
        target_duration = float(os.environ.get("TARGET_DURATION", "5.0"))

        with open(episode_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        scene_data = data["scenes"][scene_idx]
        heading_text = scene_data.get("heading", data.get("title", "How It Works"))
        nodes = scene_data.get("nodes", ["Input", "Process", "Output"])
        highlight_idx = scene_data.get("highlight_index", -1)
        is_alert = scene_data.get("alert", False)
        footer_text = scene_data.get("footer", "")

        heading = Text(heading_text, font_size=34, color=WHITE).to_edge(UP, buff=0.6)
        self.play(Write(heading), run_time=0.7)
        elapsed = 0.7

        # Build connected system nodes dynamically
        elements = []
        node_boxes = []
        for i, label in enumerate(nodes):
            accent = RED if (is_alert and i == highlight_idx) else (YELLOW if i == highlight_idx else BLUE)
            box = RoundedRectangle(corner_radius=0.2, width=2.8, height=1.3, color=accent, stroke_width=4)
            txt = Text(label, font_size=22, color=WHITE).move_to(box)
            if txt.width > 2.5:
                txt.scale_to_fit_width(2.5)
            group = VGroup(box, txt)
            node_boxes.append(group)
            elements.append(group)

            if i < len(nodes) - 1:
                arrow_color = RED if is_alert else GREEN
                elements.append(Arrow(LEFT_POINT := [0, 0, 0], [0.9, 0, 0], color=arrow_color, buff=0.05))

        diagram = VGroup(*elements).arrange(RIGHT, buff=0.35)
        if diagram.width > 12.2:
            diagram.scale_to_fit_width(12.2)

        self.play(FadeIn(diagram, shift=UP * 0.2), run_time=0.9)
        elapsed += 0.9

        if 0 <= highlight_idx < len(node_boxes):
            self.play(Indicate(node_boxes[highlight_idx], color=ORANGE if is_alert else YELLOW), run_time=0.8)
            elapsed += 0.8

        if footer_text:
            footer = Text(footer_text, font_size=24, color=ORANGE if is_alert else GREEN).to_edge(DOWN, buff=0.7)
            if footer.width > 12.0:
                footer.scale_to_fit_width(12.0)
            self.play(Write(footer), run_time=0.6)
            elapsed += 0.6

        remaining = max(0.2, target_duration - elapsed)
        self.wait(remaining)
