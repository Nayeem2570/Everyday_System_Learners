# Everyday_System_Learners

An open-source, data-driven video compiler that turns structured JSON storyboards into narrated, captioned educational explainer videos about overlooked everyday systems—from local power grids and water infrastructure to household engineering.

## Repository Structure
- `build_video.py` — End-to-end CLI compiler that synthesizes voiceover audio, times animations, generates `.srt` subtitles, and exports the final `.mp4`.
- `visuals/diagram_scene.py` — Dynamic **Manim Community** scene renderer that builds and paces system flow diagrams directly from JSON data.
- `prompts/episode-json.md` — Structured LLM prompt template for converting everyday technical topics into scene-by-scene JSON storyboards.
- `examples/01-circuit-breaker/episode.json` — Ready-to-run sample episode explaining how a home circuit breaker trips during an overload.

## Quickstart
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Compile the sample episode:
   ```bash
   python build_video.py examples/01-circuit-breaker/episode.json
   ```

Your finished, subtitled video will be saved to `output/episode.mp4`.

## License
Released under the [MIT License](LICENSE). Anyone is free to reuse, remix, or translate these workflows for educational content.
