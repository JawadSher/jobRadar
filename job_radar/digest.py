"""Build a polished, email-client-friendly HTML job digest."""
from __future__ import annotations

import html
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .fetch import Job

NAVY = "#17324d"
BLUE = "#1769aa"
INK = "#263445"
MUTED = "#687789"
LINE = "#dce4ec"
PALE = "#f4f7fa"
WHITE = "#ffffff"


def _badge(score: float | None) -> str:
    value = score or 0
    color, background = ("#17643a", "#e8f5ed") if value >= 8.5 else (
        ("#795300", "#fff4d6") if value >= 7 else ("#526173", "#edf1f5"))
    return (f'<span style="display:inline-block;padding:5px 9px;border-radius:4px;'
            f'background:{background};color:{color};font-size:13px;font-weight:700;'
            f'white-space:nowrap">{value:.1f} / 10</span>')


def _list(items: list[str]) -> str:
    if not items:
        return ""
    rows = "".join(
        f'<tr><td style="padding:0 0 6px 0;color:{INK};font-size:14px;'
        f'line-height:1.55;vertical-align:top">&bull;&nbsp; {html.escape(str(item))}</td></tr>'
        for item in items
    )
    return f'<table role="presentation" cellpadding="0" cellspacing="0" border="0">{rows}</table>'


def _section(label: str, content: str) -> str:
    if not content:
        return ""
    return (f'<tr><td style="padding:16px 20px 0 20px">'
            f'<div style="margin-bottom:7px;color:{MUTED};font-size:11px;'
            f'font-weight:700;letter-spacing:.08em;text-transform:uppercase">{label}</div>'
            f'{content}</td></tr>')


def _paragraph(text: str) -> str:
    if not text:
        return ""
    return (f'<div style="color:{INK};font-size:14px;line-height:1.6">'
            f'{html.escape(text)}</div>')


def _card(job: Job, index: int) -> str:
    draft = job.draft or {}
    meta = " &nbsp;&middot;&nbsp; ".join(
        html.escape(value) for value in (job.company, job.location or "Location not listed", job.ats)
        if value
    )
    cover = draft.get("cover_note")
    cover_content = (f'<div style="padding:14px;background:{PALE};border:1px solid {LINE};'
                     f'color:{INK};font-size:14px;line-height:1.65;white-space:pre-wrap">'
                     f'{html.escape(cover)}</div>') if cover else ""
    parsed_url = urlsplit(job.url)
    safe_url = job.url if parsed_url.scheme in ("http", "https") and parsed_url.netloc else "#"
    url = html.escape(safe_url, quote=True)

    return f'''<tr><td style="padding:0 0 16px 0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid {LINE};background:{WHITE}">
 <tr><td style="padding:18px 20px 14px 20px;border-bottom:1px solid {LINE}">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
   <td style="color:{NAVY};font-size:18px;font-weight:700;line-height:1.35">{index:02d}. {html.escape(job.title)}</td>
   <td align="right" style="padding-left:10px;vertical-align:top">{_badge(job.score)}</td>
  </tr></table>
  <div style="padding-top:7px;color:{MUTED};font-size:13px;line-height:1.5">{meta}</div>
 </td></tr>
 <tr><td style="padding:14px 20px 0 20px">{_paragraph(job.reason or "")}</td></tr>
 {_section("Why it fits", _paragraph(draft.get("fit_summary", "")))}
 {_section("Relevant resume points", _list(draft.get("tailored_bullets", [])))}
 {_section("Gaps to consider", _list(draft.get("gaps", [])))}
 {_section("Cover note · review and edit", cover_content)}
 {_section("Questions for the hiring team", _list(draft.get("questions_to_ask", [])))}
 <tr><td style="padding:18px 20px 20px 20px">
  <a href="{url}" style="display:inline-block;padding:11px 17px;background:{BLUE};color:{WHITE};font-size:14px;font-weight:700;text-decoration:none">View job posting</a>
  <div style="padding-top:9px;color:{MUTED};font-size:11px;line-height:1.4">Job ID: {html.escape(job.job_id)}</div>
 </td></tr>
</table></td></tr>'''


def build(jobs: list[Job], scanned: int, candidates: int, stats: dict) -> tuple[str, str]:
    pakistan_time = timezone(timedelta(hours=5))
    today = datetime.now(pakistan_time).strftime("%A, %d %B %Y")
    subject = (f"{len(jobs)} job{'s' if len(jobs) != 1 else ''} matched your profile | {today}"
               if jobs else f"Daily job search update | {today}")

    if jobs:
        body = "".join(_card(job, index) for index, job in enumerate(jobs, start=1))
    else:
        body = f'''<tr><td style="padding:24px;background:{PALE};border:1px solid {LINE};color:{INK};font-size:14px;line-height:1.6">
        No new roles cleared your match threshold today. We checked {scanned} postings; {candidates} passed the initial filters.
        </td></tr>'''

    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#eef2f6;font-family:Arial,Helvetica,sans-serif;color:{INK}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#eef2f6">
 <tr><td align="center" style="padding:28px 12px">
  <table role="presentation" width="640" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:640px">
   <tr><td style="padding:24px 24px 20px 24px;background:{NAVY};color:{WHITE}">
    <div style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#c5d5e4">Job Radar &nbsp;|&nbsp; Daily Briefing</div>
    <div style="padding-top:10px;font-size:25px;font-weight:700;line-height:1.2">Your job matches</div>
    <div style="padding-top:8px;color:#e0e9f1;font-size:13px">{today}</div>
   </td></tr>
   <tr><td style="padding:16px 18px;background:{WHITE};border-bottom:1px solid {LINE}">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
     <td style="width:33%;color:{MUTED};font-size:12px">POSTINGS SCANNED<br><strong style="display:inline-block;padding-top:4px;color:{NAVY};font-size:17px">{scanned}</strong></td>
     <td style="width:34%;color:{MUTED};font-size:12px">PASSED FILTERS<br><strong style="display:inline-block;padding-top:4px;color:{NAVY};font-size:17px">{candidates}</strong></td>
     <td style="width:33%;color:{MUTED};font-size:12px">PROFILE MATCHES<br><strong style="display:inline-block;padding-top:4px;color:{NAVY};font-size:17px">{len(jobs)}</strong></td>
    </tr></table>
   </td></tr>
   <tr><td style="padding:18px 0 0 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{body}</table></td></tr>
   <tr><td style="padding:14px 4px 0 4px;color:{MUTED};font-size:12px;line-height:1.6">
    Application materials are drafts. Review the role and verify every claim before applying. Job Radar never submits applications.
    <br><br>Tracker: {stats.get('tracked', 0)} roles recorded &nbsp;&middot;&nbsp; {stats.get('applied', 0)} marked applied
   </td></tr>
  </table>
 </td></tr>
</table></body></html>'''
    return subject, document


def write(html_doc: str, path: str | Path = "out/digest.html") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html_doc, encoding="utf-8")
    return path
