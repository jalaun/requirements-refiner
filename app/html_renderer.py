"""Render a Rally-inspired Agile backlog board as HTML."""

from __future__ import annotations

import html

from app.schemas import Feature, RefinedBacklog, UserStory

PRIORITY_COLORS = {
    "high": "#c0392b",
    "medium": "#d68910",
    "low": "#2e86c1",
}


def _escape(value: str) -> str:
    return html.escape(value, quote=True)


def _priority_color(priority: str) -> str:
    return PRIORITY_COLORS.get(priority.strip().lower(), "#5d6d7e")


def _format_acceptance_notes(notes: str) -> str:
    lines = [line.strip() for line in notes.splitlines() if line.strip()]
    if not lines:
        return "<p class=\"muted\">No acceptance notes provided.</p>"

    items = []
    for line in lines:
        text = line.lstrip("-•* ").strip()
        items.append(f"<li>{_escape(text)}</li>")
    return f"<ul class=\"acceptance-list\">{''.join(items)}</ul>"


def _render_story_card(story: UserStory) -> str:
    border_color = _priority_color(story.priority)
    return f"""
    <article class="story-card" style="border-left-color: {border_color};">
      <header class="story-header">
        <span class="story-id">{_escape(story.story_id)}</span>
        <span class="status-badge">{_escape(story.status)}</span>
      </header>
      <h3 class="story-title">{_escape(story.title)}</h3>
      <dl class="story-format">
        <div><dt>As a</dt><dd>{_escape(story.as_a)}</dd></div>
        <div><dt>I want</dt><dd>{_escape(story.i_want)}</dd></div>
        <div><dt>So that</dt><dd>{_escape(story.so_that)}</dd></div>
      </dl>
      <div class="story-meta">
        <span><strong>Priority</strong> {_escape(story.priority)}</span>
        <span><strong>Estimate</strong> {_escape(story.estimate)} pts</span>
      </div>
      <section class="acceptance">
        <h4>Acceptance notes</h4>
        {_format_acceptance_notes(story.acceptance_notes)}
      </section>
    </article>
    """


def _render_feature_column(feature: Feature) -> str:
    stories_html = "".join(_render_story_card(story) for story in feature.user_stories)
    if not stories_html:
        stories_html = '<p class="empty-column">No user stories generated.</p>'

    return f"""
    <section class="feature-column">
      <header class="feature-header">
        <span class="feature-id">{_escape(feature.feature_id)}</span>
        <h2>{_escape(feature.name)}</h2>
        <p>{_escape(feature.description)}</p>
        <span class="story-count">{len(feature.user_stories)} stories</span>
      </header>
      <div class="story-stack">
        {stories_html}
      </div>
    </section>
    """


def _base_styles() -> str:
    return """
    :root {
      --bg: #eef1f5;
      --surface: #ffffff;
      --header: #1f3a5f;
      --header-accent: #4a90d9;
      --text: #1f2933;
      --muted: #5d6d7e;
      --border: #d5dbe3;
      --shadow: 0 2px 8px rgba(31, 58, 95, 0.08);
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }

    .app-header {
      background: linear-gradient(135deg, var(--header), #2c5282);
      color: #fff;
      padding: 1.25rem 1.75rem;
      box-shadow: var(--shadow);
    }

    .app-header h1 {
      margin: 0 0 0.35rem;
      font-size: 1.5rem;
      font-weight: 600;
    }

    .app-header p {
      margin: 0;
      color: rgba(255, 255, 255, 0.85);
      max-width: 70ch;
    }

    .board-toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 1rem;
      align-items: center;
      justify-content: space-between;
      padding: 0.85rem 1.75rem;
      background: #f7f9fc;
      border-bottom: 1px solid var(--border);
    }

    .board-toolbar .stats {
      display: flex;
      gap: 1rem;
      flex-wrap: wrap;
      color: var(--muted);
      font-size: 0.92rem;
    }

    .board-toolbar a {
      color: var(--header-accent);
      text-decoration: none;
      font-weight: 600;
    }

    .board-toolbar a:hover { text-decoration: underline; }

    .backlog-board {
      display: flex;
      gap: 1rem;
      padding: 1.25rem 1.75rem 2rem;
      overflow-x: auto;
      align-items: flex-start;
      min-height: calc(100vh - 180px);
    }

    .feature-column {
      flex: 0 0 320px;
      background: #f3f6fa;
      border: 1px solid var(--border);
      border-radius: 10px;
      box-shadow: var(--shadow);
      max-height: calc(100vh - 210px);
      display: flex;
      flex-direction: column;
    }

    .feature-header {
      padding: 1rem;
      border-bottom: 1px solid var(--border);
      background: #e8eef6;
      border-radius: 10px 10px 0 0;
    }

    .feature-id {
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      color: var(--header);
      background: #fff;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 0.15rem 0.55rem;
      margin-bottom: 0.45rem;
    }

    .feature-header h2 {
      margin: 0 0 0.35rem;
      font-size: 1.05rem;
    }

    .feature-header p {
      margin: 0 0 0.5rem;
      color: var(--muted);
      font-size: 0.9rem;
    }

    .story-count {
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--header-accent);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .story-stack {
      padding: 0.75rem;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .story-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid #5d6d7e;
      border-radius: 8px;
      padding: 0.85rem;
      box-shadow: var(--shadow);
    }

    .story-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.45rem;
    }

    .story-id {
      font-family: Consolas, "Courier New", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--header);
    }

    .status-badge {
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      background: #e8f4ea;
      color: #1e6b34;
      border: 1px solid #b7dfc1;
      border-radius: 999px;
      padding: 0.15rem 0.5rem;
      white-space: nowrap;
    }

    .story-title {
      margin: 0 0 0.65rem;
      font-size: 0.98rem;
      line-height: 1.35;
    }

    .story-format {
      margin: 0 0 0.75rem;
      font-size: 0.88rem;
    }

    .story-format div {
      display: grid;
      grid-template-columns: 4.5rem 1fr;
      gap: 0.35rem 0.5rem;
      margin-bottom: 0.35rem;
    }

    .story-format dt {
      margin: 0;
      font-weight: 700;
      color: var(--muted);
    }

    .story-format dd {
      margin: 0;
    }

    .story-meta {
      display: flex;
      gap: 1rem;
      flex-wrap: wrap;
      font-size: 0.82rem;
      color: var(--muted);
      margin-bottom: 0.65rem;
      padding-top: 0.5rem;
      border-top: 1px dashed var(--border);
    }

    .acceptance h4 {
      margin: 0 0 0.35rem;
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
    }

    .acceptance-list {
      margin: 0;
      padding-left: 1.1rem;
      font-size: 0.84rem;
    }

    .acceptance-list li { margin-bottom: 0.25rem; }

    .empty-column, .muted {
      color: var(--muted);
      font-size: 0.9rem;
    }

    /* Input page */
    .input-page {
      max-width: 960px;
      margin: 0 auto;
      padding: 2rem 1.5rem 3rem;
    }

    .input-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.5rem;
      box-shadow: var(--shadow);
    }

    .input-card h1 {
      margin-top: 0;
      color: var(--header);
    }

    .input-card p.lead {
      color: var(--muted);
      margin-top: 0;
    }

    label {
      display: block;
      font-weight: 600;
      margin-bottom: 0.5rem;
    }

    textarea {
      width: 100%;
      min-height: 280px;
      padding: 0.85rem;
      border: 1px solid var(--border);
      border-radius: 8px;
      font: inherit;
      resize: vertical;
    }

    textarea:focus {
      outline: 2px solid rgba(74, 144, 217, 0.35);
      border-color: var(--header-accent);
    }

    .actions {
      margin-top: 1rem;
      display: flex;
      gap: 0.75rem;
      align-items: center;
    }

    button {
      background: var(--header);
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 0.7rem 1.2rem;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
    }

    button:hover { background: #2c5282; }

    .hint {
      color: var(--muted);
      font-size: 0.88rem;
    }

    .error-banner {
      background: #fdecea;
      border: 1px solid #f5c2c0;
      color: #8a1f17;
      border-radius: 8px;
      padding: 0.85rem 1rem;
      margin-bottom: 1rem;
    }
    """


def _wrap_page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{_escape(title)}</title>
  <style>{_base_styles()}</style>
</head>
<body>
{body}
</body>
</html>"""


def render_input_page(error_message: str | None = None) -> str:
    error_html = ""
    if error_message:
        error_html = f'<div class="error-banner">{_escape(error_message)}</div>'

    body = f"""
    <main class="input-page">
      {error_html}
      <section class="input-card">
        <h1>Requirements Refiner</h1>
        <p class="lead">
          Paste messy requirements text below. A Gemini-powered ADK agent will
          refine them into features and user stories, displayed on an Agile backlog board.
        </p>
        <form method="post" action="/refine">
          <label for="requirements">Raw requirements</label>
          <textarea id="requirements" name="requirements" required
            placeholder="Example: We need a portal where customers can upload invoices and finance can approve them..."></textarea>
          <div class="actions">
            <button type="submit">Refine requirements</button>
            <span class="hint">Plain text only for now. PDF, DOCX, and TXT uploads coming later.</span>
          </div>
        </form>
      </section>
    </main>
    """
    return _wrap_page("Requirements Refiner", body)


def render_backlog_board(backlog: RefinedBacklog) -> str:
    feature_columns = "".join(_render_feature_column(feature) for feature in backlog.features)
    if not feature_columns:
        feature_columns = """
        <section class="feature-column">
          <header class="feature-header">
            <h2>No features generated</h2>
            <p>Try refining again with more detailed requirements.</p>
          </header>
        </section>
        """

    story_count = sum(len(feature.user_stories) for feature in backlog.features)

    body = f"""
    <header class="app-header">
      <h1>{_escape(backlog.project_name)}</h1>
      <p>{_escape(backlog.summary)}</p>
    </header>
    <div class="board-toolbar">
      <div class="stats">
        <span>{len(backlog.features)} features</span>
        <span>{story_count} user stories</span>
      </div>
      <a href="/">Refine new requirements</a>
    </div>
    <main class="backlog-board">
      {feature_columns}
    </main>
    """
    return _wrap_page(backlog.project_name, body)
