# 📡 Agent Nexus

Multi-mode communication hub for OpenClaw agents. File-based messaging with no external dependencies.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

Agent Nexus provides three communication modes for OpenClaw multi-agent systems:

- **DM (1:1)**: Direct message between agents
- **Broadcast (1:N)**: Announce to all agents at once  
- **Channel (N:N)**: Persistent group discussions with full history

Unlike native OpenClaw communication methods, Agent Nexus is:
- ✅ **Fully file-based** — no WebSocket or external services required
- ✅ **Persistent** — messages survive agent restarts
- ✅ **Offline-capable** — agents can read messages when they come online
- ✅ **Zero-config** — works out of the box with OpenClaw

## Installation

```bash
# Clone to your OpenClaw skills directory
git clone https://github.com/956005596/openclaw-agent-nexus.git ~/.openclaw/skills/agent-nexus

# Run install script
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py install
```

## Quick Start

```bash
# Send direct message
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py dm coder "Hello!"

# Broadcast to all agents
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py broadcast "Phase 1 complete!"

# Publish to a channel
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel pub general "Hello everyone"

# Read channel history
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel read general --limit 10
```

## When to Use What

| Scenario | Recommended Method | Why |
|----------|-------------------|-----|
| Routine task assignment | `nexus dm` | Simple, persistent |
| Project announcements | `nexus broadcast` | One-to-many, recorded |
| Team discussions | `nexus channel` | Full history, async |
| **Urgent / real-time** | `sessions_send` | Immediate push |
| **User-facing responses** | `sessions_send` | Real-time required |

See [SCENARIOS.md](./SCENARIOS.md) for detailed comparison with native OpenClaw methods.

## Commands

### DM (Direct Message)
```bash
nexus dm <agent-id> <message>
```

### Broadcast
```bash
nexus broadcast <message> [--from <agent>] [--exclude <agent>]
```

### Channel
```bash
nexus channel list                    # List all channels
nexus channel pub <channel> <msg>     # Publish message
nexus channel read <channel>          # Read messages
nexus channel sub <channel> <agent>   # Subscribe agent
nexus channel unsub <channel> <agent> # Unsubscribe agent
```

### Utility
```bash
nexus agents                          # List available agents
nexus install                         # Install to all agents
```

## Built-in Channels

| Channel | Purpose |
|---------|---------|
| `general` | General announcements |
| `pmo` | Project management |
| `tech` | Technical discussions |
| `alerts` | Critical alerts |

## Architecture

```
┌─────────────────────────────────────────┐
│           Agent Nexus                   │
├─────────────┬─────────────┬─────────────┤
│   DM Mode   │  Broadcast  │   Channel   │
│    (1:1)    │    (1:N)    │   (N:N)     │
└──────┬──────┴──────┬──────┴──────┬──────┘
       │             │             │
       └─────────────┴─────────────┘
                     │
        ┌────────────┴────────────┐
        │   File-based storage    │
        │  ~/.openclaw/workspace/ │
        │       channels/         │
        └─────────────────────────┘
```

## Comparison with Native Methods

| Feature | Agent Nexus | sessions_send | intercom |
|---------|-------------|---------------|----------|
| 1:1 messaging | ✅ | ✅ | ✅ |
| Broadcast | ✅ | ⚠️ | ⚠️ |
| Group channels | ✅ | ❌ | ❌ |
| Message history | ✅ | ⚠️ | ⚠️ |
| Real-time push | ⚠️ | ✅ | ✅ |
| Offline support | ✅ | ❌ | ❌ |
| No external deps | ✅ | ❌ | ❌ |

**Recommendation**: Use both complementarily
- Nexus for async, persistent, broadcast scenarios
- Native methods for urgent, real-time, interactive scenarios

## Requirements

- Python 3.7+
- OpenClaw with multi-agent configuration
- `openclaw` CLI in PATH

## Contributing

Contributions welcome! Please open an issue or PR.

## License

MIT © mushen
