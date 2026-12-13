<p>
  <img src="docs/assets/hero-v2.png" alt="Contextual Writing: Your context. Your voice." width="1200">
</p>

# Contextual Writing

Contextual Writing brings ten coordinated writing skills to **Claude Code and Codex**. Use them in German or English for applications, academic work, professional communication, research, slides, and more.

**Example edit for a note to a colleague**

> I wanted to reach out to ask whether you might potentially have time to discuss the proposal.

A more direct version reads “Do you have time to discuss the proposal?”

[Get started](#get-started) &nbsp;&nbsp; [How it works](#how-it-works) &nbsp;&nbsp; [Personal learning](#optional-personal-learning) &nbsp;&nbsp; [Skills](#the-skills) &nbsp;&nbsp; [Templates](#templates)

[![Validation status](https://github.com/optimelv/contextual-writing-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/optimelv/contextual-writing-skill/actions/workflows/validate.yml) [![MIT license](https://img.shields.io/badge/license-MIT-a3422e?labelColor=242421)](LICENSE)

## Get started

### Claude Code

Add the marketplace and install the plugin inside Claude Code:

```text
/plugin marketplace add optimelv/contextual-writing-skill
/plugin install contextual-writing@contextual-writing
```

<details>
<summary><strong>Update or uninstall</strong></summary>

```text
/plugin marketplace update contextual-writing
/plugin update contextual-writing@contextual-writing
```

```text
/plugin uninstall contextual-writing@contextual-writing
```

Restart Claude Code if prompted after an update.

</details>

### Codex and other agents

From your project directory, install all ten skills using the [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add optimelv/contextual-writing-skill --skill '*'
```

Choose your agent when prompted. To install directly for Codex:

```bash
npx skills add optimelv/contextual-writing-skill --skill '*' --agent codex --yes
```

This requires Node.js and npm. Keep `'*'` quoted: the skills share supporting files. If you already use the Codex plugin, keep that installation and invoke `$contextual-writing`; you do not need a second installation through npx.

## How it works

1. **Start with your material.** The main skill considers your brief, the reader, the format, and the sources you provide.
2. **Choose the right workflow.** A focused skill handles the task, whether that is an application, an email, a research question, or a slide narrative.
3. **Write and review.** The agent preserves facts, citations, uncertainty, and deliberate cuts; follows your instructions; and checks the submission requirements you provide.

Good passages can stay as they are. The aim is to make a text work for its purpose while leaving room for your judgment.

### A small example

A fictional applicant mapped an onboarding workflow and helped implement it for three customers.

| Before | After |
| :--- | :--- |
| “I spearheaded a transformative onboarding initiative, driving significant customer success and operational excellence.” | “I mapped the onboarding workflow and supported implementation for three customers.” |

### Try it with your own material

```text
Write a cover letter using my CV and this job description. Ask if you
need more detail about my experience. Write in German.
```

```text
Edit this discussion paragraph for clarity. Keep the citations and
qualifiers, and do not add conclusions the findings do not support.
```

```text
Draft a short email using this company update and our pilot result.
Do not assume the company has the problem we solve. End with one clear ask.
```

## Optional personal learning

If you want the skill to adapt to your preferences over time, ask your agent:

```text
Enable personal writing learning. Use my feedback as flexible guidance
for the kinds of writing it applies to.
```

Learning is **off until you enable it**. It starts with an empty personal profile. Explicit reusable preferences and patterns supported by independent feedback can become context-specific guidance; a one-off correction stays with its task. The skill does not import another person's writing profile or invent fixed sentence lengths.

The profile lives outside the plugin and your project, by default at `~/.config/contextual-writing/personal-writing`. The agent needs permission to read and update it. Guidance included in a request is also available to the model provider processing that request.

You can ask the agent to review, correct, forget, or pause your preferences. It keeps previous revisions for recovery; deleting the profile directory, including `versions`, removes those stored files. Learning and consolidation happen during writing work. The plugin does not run an always-on service or schedule a nightly review on its own.

## The skills

The main skill selects the relevant workflow. You can also invoke a focused skill directly.

| Skill | For |
| --- | --- |
| `contextual-writing` | Choosing the workflow, language, and relevant writing guidance |
| `write-career-documents` | CVs, cover letters, applications, career outreach, and profiles |
| `write-professional-communication` | Emails, memos, follow-ups, reports, and administrative messages |
| `write-commercial-content` | Sales outreach, marketing, customer, and partner communication |
| `write-academic-content` | Academic drafting and revision from supplied sources |
| `write-research-content` | Source research and fact-checking |
| `write-slides-and-strategy` | Slide narratives, pitches, and strategy presentations |
| `write-general-content` | Articles, essays, newsletters, posts, and website copy |
| `edit-and-humanize` | Editing, style matching, and translation review |
| `teach-and-explain` | Explanations, tutoring, and study material |

In Codex, only the main skill is configured for automatic selection. Other agents use their own discovery rules.

## Templates

Three fictional English examples, each on one A4 page. Open a preview to read the PDF or download the editable Word file.

| Dense CV | Early-career CV | Cover letter |
| :---: | :---: | :---: |
| [![Dense CV preview](docs/previews/generic-cv-template-1.png)](docs/previews/generic-cv-template.pdf) | [![Early-career CV preview](docs/previews/generic-cv-template-early-career-1.png)](docs/previews/generic-cv-template-early-career.pdf) | [![Cover letter preview](docs/previews/generic-cover-letter-template-1.png)](docs/previews/generic-cover-letter-template.pdf) |
| [PDF](docs/previews/generic-cv-template.pdf) &nbsp;&nbsp; [Word](skills/write-career-documents/assets/generic-cv-template.docx) | [PDF](docs/previews/generic-cv-template-early-career.pdf) &nbsp;&nbsp; [Word](skills/write-career-documents/assets/generic-cv-template-early-career.docx) | [PDF](docs/previews/generic-cover-letter-template.pdf) &nbsp;&nbsp; [Word](skills/write-career-documents/assets/generic-cover-letter-template.docx) |

Replace the example content with your own experience. Layout and length should follow the application requirements.

## Requirements and validation

The plugin provides writing instructions and templates. Research needs web access; creating Word, PDF, or slide files needs document tools, which are not included. Optional personal learning needs Python 3 and a writable private profile directory. The research skill covers focused questions and fact-checking, not a full literature review or legal advice.

To check package structure and helper scripts:

```bash
python3 scripts/run_tests.py
```

To review generated writing, use the [example tasks](tests/forward_cases.json) and [review guide](tests/FORWARD_TESTING.md). If you [report a problem](https://github.com/optimelv/contextual-writing-skill/issues), include the prompt, expected result, actual output, and model/plugin version; remove private information first.

---

[MIT license](LICENSE) &nbsp;&nbsp; [Sources and acknowledgments](NOTICE.md)
