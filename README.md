# reasoning-skills

Independent, platform-agnostic skills for clear, evidence-based work with AI agents. Each works on its own; none requires a particular model, subagent, or orchestration engine.

## Why “Core Skills”?

**Core Skills** is the project. **Reasoning Skills** (`reasoning-skills`) is the installable plugin name.

“Core” means reusable building blocks for reasoning, modeling, design, and verification. It does not mean introductory skills, defaults inherited by every agent, or a required sequence. Use one skill directly, compose several in a workflow, or substitute an equivalent capability your host already provides.

The **harness** (the host or workflow that runs the agent) owns skill selection and sequencing, permissions, approvals, and tool access. Each skill describes how to perform its task and what result to hand back when invoked. Installing the plugin does not guarantee any particular skill is selected, and a skill does not override host instructions or grant additional authority.

For example, if a harness already has a verification stage, it can call `validate` inside that stage or keep its existing checks. It does not need a second verification stage just because the plugin is installed. If a testable specification already exists, a workflow can also go straight to `plan` without invoking `specify`.

| Skill | Use it to |
| --- | --- |
| `define` | Keep technical terms and concept boundaries accurate; settle what a term means. |
| `research` | Find and assess external evidence, check current status, fact-check claims. |
| `model` | Represent a domain or system explicitly: concepts, relationships, states, or rules. |
| `analyze` | Explain components, relationships, causes, and trade-offs of a subject. |
| `evaluate` | Judge one option, or compare options, against explicit criteria. |
| `review` | Critique a document, code, design, or plan for defects and risks. |
| `validate` | Check a result against requirements or acceptance criteria and report pass, fail, or incomplete. |
| `specify` | Turn a need into scoped requirements and observable acceptance criteria. |
| `design` | Choose a solution structure, responsibilities, and interfaces with rationale. |
| `plan` | Turn a goal into a sequenced plan with deliverables, dependencies, and risks. |
| `investigate` | Discover what is unknown about a need, incident, or question through targeted inquiry. |

### Choose by the result you need

- **Define vs. Specify:** “What does session mean?” → Define. “What must a session do after expiry?” → Specify.
- **Investigate vs. Research:** Missing facts from people or relevant systems → Investigate. Independent external sources and fact-checking → Research.
- **Analyze vs. Evaluate:** Explain evidence, causes, or trade-offs → Analyze. Recommend an option against criteria → Evaluate.
- **Review vs. Validate:** Find defects and risks in an artifact → Review. Check it against criteria and report pass, fail, or incomplete → Validate.
- **Analyze vs. Model:** Explain why a workflow behaves as it does → Analyze. Make its states, transitions, or rules explicit in text, a table, or a diagram → Model.
- **Model vs. Design:** Represent what is true of the domain or system → Model. Choose components, state owners, and interfaces for a solution → Design.
- **Specify vs. Design vs. Plan:** State behavior and acceptance criteria → Specify. Choose the solution structure → Design. Sequence delivery work → Plan.

These are handoffs, not a mandatory sequence. For example, Investigate can clarify an open requirement, Specify can capture it, and Validate can later check it. Load the skill for the requested result first, not one that merely matches a word in the prompt.

## Install

> Installing from the GitHub marketplace was tested on Claude Code 2.1.322 and Codex 0.167.0 (2026-11-11) with the CLI commands in [docs/INSTALL.md](docs/INSTALL.md). The in-session slash forms below and Codex's interactive `/plugins` browser were not tested.

Claude Code:

```text
/plugin install reasoning-skills --marketplace bassemZohdy/core-skills
```

Codex:

```text
codex plugin marketplace add bassemZohdy/core-skills
```

then open `/plugins` in the Codex CLI.

Cursor, GitHub Copilot (VS Code and Copilot CLI), Google Antigravity, OpenClaw, Gemini CLI, OpenCode, Windsurf and other skills-only hosts: see [docs/INSTALL.md](docs/INSTALL.md). Those packages follow each vendor's published plugin format but have not been installed or run on those hosts.

## Use

- Claude Code: plugin skills are namespaced, for example `/reasoning-skills:plan`. Skills also load automatically when a task matches their description.
- Codex: mention a skill with `$`, for example `$plan`, or use `/skills`.

## Layout

Canonical skill definitions are in `plugin/skills/<name>/SKILL.md`; the Claude (`plugin/.claude-plugin/`), Codex (`plugin/.codex-plugin/`), Cursor (`plugin/.cursor-plugin/`), Antigravity (`plugin/.antigravity-plugin/`) and Agent Plugins (`plugin/plugin.json`, read by Copilot) manifests all point at that one directory. Do not copy the definitions into platform-specific folders.

## Development

```text
python scripts/check.py                      # structural and packaging checks
python -m unittest discover -s tests         # tests for the checker
```

The checker does not launch Claude or Codex and cannot prove behavioral compatibility. Open work is tracked in [TODO.md](TODO.md); release gates are in [docs/RELEASE-CHECKLIST.md](docs/RELEASE-CHECKLIST.md).

## Provenance and status

The original eight skills were migrated from `bassemZohdy/ai-skills` main and have been edited here since; Specify, Model, and Design were added here (see [docs/PROVENANCE.md](docs/PROVENANCE.md)). Results of the Claude Code evals are in [docs/EVALS.md](docs/EVALS.md); there is no cross-agent evaluation beyond a Codex install and one invocation.

## License

Licensed under the Apache License 2.0 ([LICENSE](LICENSE)). Each `SKILL.md` declares `license: Apache-2.0`, and both plugin manifests carry the same identifier. Maintained by Bassem Zohdy (author in the plugin manifests).

## Privacy

The skills collect nothing and make no network requests of their own. See the [privacy policy](PRIVACY.md).
