# Communication Scenarios: Agent Nexus vs Native Methods

This document helps you choose the right communication method for different scenarios in OpenClaw multi-agent systems.

## Quick Comparison

| Scenario | Agent Nexus | Native sessions_send | Native intercom |
|----------|-------------|---------------------|-----------------|
| **1:1 Private Message** | ✅ `nexus dm` | ✅ `sessions_send` | ✅ `intercom send` |
| **1:N Broadcast** | ✅ `nexus broadcast` | ⚠️ Loop required | ⚠️ Loop required |
| **N:N Group Chat** | ✅ `nexus channel` | ❌ Not supported | ❌ Not supported |
| **Message History** | ✅ File-based persistence | ⚠️ Session logs only | ⚠️ Session logs only |
| **Real-time Push** | ⚠️ Polling | ✅ WebSocket push | ✅ WebSocket push |
| **Offline Messages** | ✅ Always available | ❌ Session-dependent | ❌ Session-dependent |
| **No External Dependencies** | ✅ Pure file-based | ❌ Requires running agent | ❌ Requires running agent |

## Detailed Scenarios

### Scenario 1: Routine Task Assignment
**Use Case**: Assigning development tasks to engineer

**Recommended**: Agent Nexus DM
```bash
nexus dm coder "Implement user authentication for Phase 2"
```

**Why**: Simple, persistent, no need for real-time response

---

### Scenario 2: Project-wide Announcement
**Use Case**: Notifying all agents that research phase is complete

**Recommended**: Agent Nexus Broadcast
```bash
nexus broadcast "Phase 2 research completed. Architecture phase starting."
```

**Why**: One command reaches everyone, message persists for offline agents

---

### Scenario 3: Persistent Team Discussion
**Use Case**: Architecture discussion that spans multiple days

**Recommended**: Agent Nexus Channel
```bash
# Start discussion
nexus channel pub tech-arch "Proposal: Use microservices for scalability"

# Engineers review and respond
nexus channel read tech-arch --limit 20

# Subscribe to stay updated
nexus channel sub tech-arch coder
```

**Why**: Full history, async-friendly, subscription model

---

### Scenario 4: Urgent Blocker Resolution
**Use Case**: Engineer blocked, needs immediate architect input

**Recommended**: Native sessions_send or intercom
```javascript
// This triggers immediate agent response
sessions_send({
  sessionKey: "agent:architect:feishu:direct:ou_xxx",
  message: "URGENT: API design conflict blocking implementation"
})
```

**Why**: Real-time push, immediate notification, faster response

---

### Scenario 5: User @ Mention Response
**Use Case**: User asks @engineer a question in group chat

**Recommended**: Native sessions_send
```javascript
// User message: "@engineer when will bug #123 be fixed?"
// Timo forwards via sessions_send to engineer
sessions_send({
  sessionKey: "agent:coder:feishu:direct:ou_xxx",
  message: "[Group mention] User asks: when will bug #123 be fixed?"
})
```

**Why**: User expects immediate response, real-time push required

---

### Scenario 6: Daily Standup Updates
**Use Case**: Each agent reports daily progress

**Recommended**: Agent Nexus Channel
```bash
# Each agent posts to daily-standup channel
nexus channel pub daily-standup "Yesterday: completed auth module. Today: start payment integration."

# Manager reads all updates
nexus channel read daily-standup --limit 10
```

**Why**: Persistent record, async-friendly, easy to scan

---

## Decision Flowchart

```
Is this urgent / needs immediate response?
├── YES → Use native sessions_send/intercom
│         (Real-time push)
└── NO → How many recipients?
    ├── 1 recipient → Use nexus dm
    ├── All agents  → Use nexus broadcast  
    └── Specific group → Use nexus channel
```

## Hybrid Approach (Recommended)

In practice, we use both methods complementarily:

```javascript
// 1. Send urgent message via native (immediate)
sessions_send({
  sessionKey: "agent:coder:feishu:direct:ou_xxx",
  message: "URGENT: Production outage detected!"
})

// 2. Also broadcast via Nexus for record (persistent)
nexus broadcast "Production outage at 2024-01-15 14:30 UTC" --from timo

// 3. Update incident channel
nexus channel pub incidents "Incident #123: API latency spike" --from timo
```

## Migration from Native Methods

If you're currently using `sessions_send` for everything:

1. **Keep** `sessions_send` for:
   - Urgent messages
   - User-triggered responses
   - Real-time collaboration

2. **Migrate** to `nexus` for:
   - Routine announcements
   - Async discussions
   - Broadcast notifications
   - Historical record keeping

## Performance Considerations

| Method | Latency | Resource Usage | Scalability |
|--------|---------|----------------|-------------|
| Nexus DM | ~100ms (file I/O) | Low | Single recipient |
| Nexus Broadcast | ~100ms + n*10ms | Low | All agents |
| Nexus Channel | ~100ms | Low | Subscribers |
| Native sessions_send | ~10ms | Medium (WebSocket) | Single recipient |
| Native intercom | ~10ms | Medium (WebSocket) | Known peers |

*Note: Nexus uses file-based storage in `~/.openclaw/workspace/channels/`*

## Best Practices

1. **Use Nexus for**: Fire-and-forget messages, announcements, async discussions
2. **Use Native for**: Urgent matters, interactive conversations, user-facing responses
3. **Never use Nexus for**: Real-time user interactions (too slow)
4. **Always include context**: Both methods benefit from clear, complete messages

## See Also

- [OpenClaw Documentation](https://docs.openclaw.ai)
- [Multi-Agent Intercom](https://github.com/openclaw/intercom)
