# Everyday Systems Video Compiler — Episode JSON Generator

Turn the requested everyday topic into a 4-scene educational explainer video formatted strictly as valid JSON for `build_video.py`.

## Topic
`[INSERT TOPIC, e.g., How a refrigerator moves heat out of cold food]`

## Rules
1. Output ONLY valid JSON (no markdown fences or commentary).
2. Keep each scene's `narration` conversational, jargon-free, and 15–25 words long.
3. Keep `nodes` to 2–4 short labels (max 3 words per node) showing how energy, water, data, or force moves through the system.
4. Set `highlight_index` (0-based) to the component currently being explained, and set `"alert": true` only when showing a failure, overload, or warning state.

## Output Schema
{
  "title": "Short Episode Title",
  "voice": "en-US-AndrewNeural",
  "scenes": [
    {
      "heading": "Scene Heading",
      "narration": "Spoken voiceover line for this scene.",
      "nodes": ["Component A", "Component B", "Component C"],
      "highlight_index": 0,
      "alert": false,
      "footer": "2-5 word takeaway"
    }
  ]
}
