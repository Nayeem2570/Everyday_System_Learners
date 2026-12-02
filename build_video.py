import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import edge_tts
import imageio_ffmpeg


def get_audio_duration(ffmpeg_exe: str, audio_path: Path) -> float:
    result = subprocess.run(
        [ffmpeg_exe, "-i", str(audio_path)],
        capture_output=True,
        text=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", result.stderr)
    if not match:
        return 5.0
    hours, minutes, seconds = map(float, match.groups())
    return hours * 3600 + minutes * 60 + seconds


def format_srt_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


async def generate_tts(text: str, output_path: Path, voice: str) -> None:
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(output_path))


async def build_episode(episode_path: str) -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    episode_file = Path(episode_path)
    data = json.loads(episode_file.read_text(encoding="utf-8"))

    build_dir = Path("build")
    output_dir = Path("output")
    build_dir.mkdir(exist_ok=True)
    output_dir.mkdir(exist_ok=True)

    voice = data.get("voice", "en-US-AndrewNeural")
    scenes = data["scenes"]
    part_files = []
    srt_entries = []
    timeline_cursor = 0.0

    for idx, scene in enumerate(scenes):
        print(f"[{idx + 1}/{len(scenes)}] Generating voiceover...")
        audio_path = build_dir / f"audio_{idx}.mp3"
        await generate_tts(scene["narration"], audio_path, voice)
        duration = get_audio_duration(ffmpeg_exe, audio_path)

        # Record subtitle timing
        start_ts = format_srt_time(timeline_cursor)
        end_ts = format_srt_time(timeline_cursor + duration)
        srt_entries.append(f"{idx + 1}\n{start_ts} --> {end_ts}\n{scene['narration']}\n")
        timeline_cursor += duration

        # Render timed Manim scene
        print(f"[{idx + 1}/{len(scenes)}] Rendering diagram ({duration:.1f}s)...")
        env = os.environ.copy()
        env["EPISODE_JSON"] = str(episode_file.resolve())
        env["SCENE_INDEX"] = str(idx)
        env["TARGET_DURATION"] = f"{duration:.2f}"

        video_name = f"scene_{idx}.mp4"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "manim",
                "-qm",
                "--media_dir",
                str(build_dir / "media"),
                "-o",
                video_name,
                "visuals/diagram_scene.py",
                "SystemDiagramScene",
            ],
            env=env,
            check=True,
        )

        rendered_clips = list((build_dir / "media" / "videos").rglob(video_name))
        if not rendered_clips:
            raise FileNotFoundError(f"Rendered clip {video_name} not found.")

        # Mux audio + video for this scene
        part_path = build_dir / f"part_{idx}.mp4"
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-i",
                str(rendered_clips[0]),
                "-i",
                str(audio_path),
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                "-t",
                f"{duration:.2f}",
                str(part_path),
            ],
            check=True,
        )
        part_files.append(part_path)

    # Write SRT captions and concatenate all scenes
    srt_path = build_dir / "captions.srt"
    srt_path.write_text("\n".join(srt_entries), encoding="utf-8")

    concat_list = build_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.name}'" for p in part_files),
        encoding="utf-8",
    )

    merged_path = build_dir / "merged.mp4"
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(merged_path),
        ],
        check=True,
    )

    final_output = output_dir / f"{episode_file.stem}.mp4"
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(merged_path),
            "-vf",
            "subtitles=build/captions.srt:force_style='Fontsize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3'",
            "-c:a",
            "copy",
            str(final_output),
        ],
        check=True,
    )
    print(f"\nDone! Video saved to: {final_output}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "examples/01-circuit-breaker/episode.json"
    asyncio.run(build_episode(target))
