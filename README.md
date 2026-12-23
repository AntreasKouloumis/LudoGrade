<p align="center"><img src=".github/icon.png" width="96" alt="LudoGrade"></p>

# LudoGrade

**Built to survive players.**

AI plugins for Unity. Each tool is an agent skill in the open [Agent Skills](https://agentskills.io) format, so it runs in Claude Code, Codex, Cursor, GitHub Copilot and other agents that read SKILL.md files. Each also ships a Unity package that works without an agent.

## Audits

| Tool | What it does | Motto |
|---|---|---|
| [HitchHunt](https://github.com/AntreasKouloumis/HitchHunt) | Finds frame spikes in Unity Profiler captures and traces them to code. | Hunt every hitch. |
| [JuicePack](https://github.com/AntreasKouloumis/JuicePack) | Game feel audit for Unity, from hitstop to haptics. | Pack a punch. |
| [WaterCrack](https://github.com/AntreasKouloumis/WaterCrack) | Shows what your design rewards and punishes, and where that differs from what you intended. | Design that holds water. |
| [SteadyHead](https://github.com/AntreasKouloumis/SteadyHead) | XR comfort and interaction audit for Unity, based on Meta's Horizon OS guidelines. | Move the player, not their lunch. |

## Remixes

| Tool | What it does | Motto |
|---|---|---|
| [Rogueliter](https://github.com/AntreasKouloumis/Rogueliter) | Turns a simple game into a roguelite with multipliers, modifiers and boss rules. | Any game, one more run. |
| [Incrementalist](https://github.com/AntreasKouloumis/Incrementalist) | Turns a huge chore into an incremental, from doing it by hand to full automation. | Number go up. |
| [Vivarist](https://github.com/AntreasKouloumis/Vivarist) | Designs zero-player games around a theme, with optional fake-currency betting. | Seal it. Watch it live. |

## Install

In Claude Code, add the marketplace once and install any tool from it:

```
/plugin marketplace add AntreasKouloumis/LudoGrade
/plugin install hitchhunt@ludograde
```

For other agents, install a tool's skill with `npx skills add AntreasKouloumis/<Tool>`. Each tool's README has its Unity package URL.

## Status

| Tool | Skill | Unity package | Evaluated |
|---|---|---|---|
| HitchHunt | Yes | Editor, 58 tests | 24 of 24 planted spikes found; blind skill eval |
| WaterCrack | Yes | Editor, 19 tests | 3 of 3 planted flaws found blind, no false alarms |
| JuicePack | Yes | Runtime, 17 tests | Next |
| Rogueliter | Yes | Runtime, 14 tests | Next |
| Incrementalist | Yes | Runtime, 21 tests | Next |
| Vivarist | Yes | Runtime, 8 tests | Next |
| SteadyHead | Yes | Editor, 19 tests | Next |

The tools release one at a time, starting with HitchHunt. Findings from every audit use one shared format: [FINDINGS.md](FINDINGS.md).

## License

MIT. Made by [Antreas Kouloumis](https://www.antreaskouloumis.com).
