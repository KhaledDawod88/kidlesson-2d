# kidlesson-2d

## What this is
A free tool that turns a small lesson file (JSON) into a short narrated cartoon video for kids up to grade 5. A boy teacher stands next to a classroom board and explains one idea in English. Works for any subject: math, science, animals, space, plants, weather, English.

## When to use it
Use it when you want a quick, free, offline lesson video and you are happy with a simple 2D cartoon look. If you want real 3D animation, use the sister repo `kidlesson-flow`, which prepares prompts for Google Flow.

## How to use it in 3 steps
1. Install: `pip install pillow numpy piper-tts`, have `ffmpeg` and `google-chrome` on your PATH, and download the default voice, Piper "Ryan" (US male, clear and calm): `en_US-ryan-medium.onnx` and `en_US-ryan-medium.onnx.json` from https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ryan/medium into a folder named `voices/`. The tool uses the first voice it finds in `voices/`; set `PIPER_MODEL` to use another. Without a voice the tool falls back to ffmpeg's built-in flite voice (robotic).
2. Copy `lessons/heart-how-it-works.json`, change the title, subject and scenes (what the teacher says, what shows on the board).
3. Run `python3 src/build.py lessons/your-lesson.json out.mp4`. The first run draws the character from the SVG files in `assets/svg`.

## Lesson file
`title`, `subject`, `subtitle` (for example the grade), `byline`, and `scenes`. Each scene has `say` (the narration), `pose` (wave, point, thumb, explain, surprised) and `board`, a list of items: `heading`, `text`, `eq` (typed equation), `bullets`, `flow` (boxes with arrows: A to B to C), `grid` (counting squares), `label`, `check`. Items appear at the time given in `at` (seconds) or spread over the narration with `"spread": true`. Text shrinks to fit the board.

## Notes
- Output is 1280x720, about 80 to 110 seconds of rendering per 40 seconds of video on one CPU.
- Sample lessons: `lessons/area-rectangle.json` (math) and `lessons/heart-how-it-works.json` (science).
- The character is an original cartoon. Check every fact in a lesson before you publish it.
- Videos made with this tool carry the byline set in the lesson file.

Sister repo: https://github.com/KhaledDawod88/kidlesson-flow
