---
name: agent-nexus
description: Multi-mode communication hub for OpenClaw agents. Supports DM (1:1), Broadcast (1:N), and Channel (N:N persistent rooms) — no Feishu/Slack dependency, fully file-based + openclaw CLI delivery.
when: "When an agent needs to send a message to one or more agents, broadcast to all, join a channel, or read channel history."
examples:
  - "Broadcast to all: Phase 1 completed"
  - "DM engineer: need architecture review"
  - "Publish to #pmo channel: design ready"
  - "Read latest messages from #general"
metadata:
  {
    "openclaw": {
      "requires": { "bins": ["python3", "openclaw"] },
      "emoji": "📡",
      "primaryEnv": null
    }
  }
---

# Agent Nexus

Multi-mode communication hub for OpenClaw agents. File-based messaging with no external dependencies.

## Features

- **DM (1:1)**: Direct message between agents
- **Broadcast (1:N)**: Announce to all agents
- **Channel (N:N)**: Persistent group discussions with history

## Installation

```bash
# Clone to your OpenClaw skills directory
git clone https://github.com/956005596/openclaw-agent-nexus.git ~/.openclaw/skills/agent-nexus

# Run install script
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py install
```

## Usage

### DM (Direct Message)
```bash
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py dm coder "Architecture doc ready"
```

### Broadcast
```bash
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py broadcast "Phase 2 research completed"
```

### Channel
```bash
# Publish to channel
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel pub pmo "Design ready"

# Read channel history
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel read pmo --limit 10

# Subscribe to channel
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel sub pmo coder
```

## When to Use What

See [SCENARIOS.md](./SCENARIOS.md) for detailed comparison with native OpenClaw communication methods.

## License

MIT
