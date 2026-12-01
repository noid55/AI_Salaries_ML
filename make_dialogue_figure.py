"""Turn the saved agent dialogue in the notebook into a narrow, chat-style HTML page.

Why: the report needs a sample dialogue (exam: "a screenshot or a sample
dialogue"). Re-running Gemini costs free-tier quota and gives a slightly
different answer each time, so we reuse the answer already saved in
notebook section 10 instead.

How it works:
1. Read AI_Salaries_ML.ipynb (a notebook is just JSON) and find the code cell
   that calls the agent (the one that mentions GEMINI_API_KEY).
2. Take its printed output and split it into one answer per question (the cell
   prints a line of dashes between the two answers).
3. Convert Gemini's Markdown (**bold**, bullet lists, ### headings) to HTML.
4. Write figures/agent_dialogue.html: 560 px wide, so a screenshot stays
   sharp when it is scaled up to the page width in Word.

Run from the project root:
    python make_dialogue_figure.py
Then open figures/agent_dialogue.html in a browser and screenshot the chat
(Windows: Win+Shift+S). Zoom the browser to 200% first for a sharper image.
"""

import html
import json
import re
from pathlib import Path

NOTEBOOK = Path("AI_Salaries_ML.ipynb")
OUTPUT = Path("figures/agent_dialogue.html")

# The two questions asked in notebook section 10, in order.
QUESTIONS = [
    "What salary band would a senior data scientist working remotely in the US get?",
    "And in Norway?",
]


def saved_agent_output(notebook_path: Path) -> str:
    """Return the printed text of the notebook cell that runs the agent."""
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] == "code" and "GEMINI_API_KEY" in source:
            return "".join("".join(out.get("text", "")) for out in cell.get("outputs", []))
    raise ValueError("No agent cell found in the notebook")


def inline(text: str) -> str:
    """Convert inline Markdown (**bold**, *italic*, `code`) to HTML."""
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def markdown_to_html(markdown: str) -> str:
    """Small Markdown converter: headings, nested bullet lists and paragraphs.

    Enough for Gemini's answers; a full library (e.g. `markdown`) would also
    work but adds a dependency.
    """
    parts, open_lists = [], 0
    for line in markdown.splitlines():
        bullet = re.match(r"^(\s*)[*-] (.*)", line)
        if bullet:
            depth = len(bullet.group(1)) // 2 + 1      # 2 spaces = one level deeper
            while open_lists < depth:
                parts.append("<ul>")
                open_lists += 1
            while open_lists > depth:
                parts.append("</ul>")
                open_lists -= 1
            parts.append(f"<li>{inline(bullet.group(2))}</li>")
            continue
        while open_lists:                               # a non-bullet line ends the list
            parts.append("</ul>")
            open_lists -= 1
        if line.startswith("[tool]") or line.strip().startswith("[tool]"):
            parts.append(f'<div class="tool">{html.escape(line.strip())}</div>')
        elif line.startswith("#"):
            parts.append(f"<h4>{inline(line.lstrip('#').strip())}</h4>")
        elif line.strip():
            parts.append(f"<p>{inline(line.strip())}</p>")
    parts.extend("</ul>" for _ in range(open_lists))
    return "\n".join(parts)


def build_page(answers: list[str]) -> str:
    messages = []
    for question, answer in zip(QUESTIONS, answers):
        messages.append(f'<div class="user"><div class="who">User</div>{html.escape(question)}</div>')
        messages.append(f'<div class="agent"><div class="who">Agent</div>{markdown_to_html(answer)}</div>')
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Agent dialogue</title>
<style>
  body {{ background: #fff; margin: 0; padding: 24px; font-family: Calibri, "Segoe UI", Arial, sans-serif; }}
  .chat {{ width: 560px; font-size: 14px; line-height: 1.35; color: #1d1d1f; }}
  .who {{ font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: .04em; color: #6b7280; margin-bottom: 4px; }}
  .user, .agent {{ border-radius: 10px; padding: 10px 14px; margin-bottom: 12px; }}
  .user {{ background: #dbe8f7; margin-left: 60px; }}
  .agent {{ background: #f3f4f6; border: 1px solid #e5e7eb; margin-right: 20px; }}
  .agent h4 {{ margin: 10px 0 4px; font-size: 14px; color: #1f3864; }}
  .agent p {{ margin: 0 0 6px; }}
  .agent ul {{ margin: 2px 0 6px; padding-left: 20px; }}
  .tool {{ font-family: Consolas, monospace; font-size: 11.5px; color: #1f4e79; margin-bottom: 3px; }}
  code {{ font-family: Consolas, monospace; font-size: 12px; }}
</style></head>
<body><div class="chat">
{chr(10).join(messages)}
</div></body></html>
"""


if __name__ == "__main__":
    text = saved_agent_output(NOTEBOOK)
    answers = [a.strip() for a in re.split(r"\n-{20,}\n", text)]
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(build_page(answers), encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(answers)} answers). Open it in a browser and take a screenshot.")
