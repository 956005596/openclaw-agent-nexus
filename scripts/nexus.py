#!/usr/bin/env python3
"""
Agent Nexus — Multi-mode communication hub for OpenClaw agents.
Modes: dm (1:1), broadcast (1:N), channel (N:N persistent rooms)
"""

import sys
import os
import json
import argparse
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────

OPENCLAW_HOME = Path.home() / ".openclaw"
CONFIG_PATH   = OPENCLAW_HOME / "openclaw.json"
CHANNELS_DIR  = OPENCLAW_HOME / "workspace" / "channels"

# ── Config ───────────────────────────────────────────────────────────────────

def load_config():
    if not CONFIG_PATH.exists():
        print("❌ openclaw.json not found"); sys.exit(1)
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)

def get_agents(config):
    return config.get("agents", {}).get("list", [])

def get_agent_ids(config):
    return [a["id"] for a in get_agents(config)]

def get_agent_sessions(config):
    """Returns {agent_id: session_id} using the sessions.json of each agent."""
    result = {}
    for agent in get_agents(config):
        aid = agent["id"]
        sessions_file = OPENCLAW_HOME / "agents" / aid / "sessions" / "sessions.json"
        if sessions_file.exists():
            try:
                sessions = json.loads(sessions_file.read_text(encoding="utf-8"))
                if sessions:
                    # pick first session
                    first = next(iter(sessions.values()))
                    result[aid] = first.get("sessionId", "main")
            except Exception:
                pass
        if aid not in result:
            result[aid] = "main"
    return result

# ── Delivery ─────────────────────────────────────────────────────────────────

def _deliver_one(agent_id, session_id, message):
    """Fire-and-forget delivery to a single agent via openclaw CLI."""
    cmd = [
        "openclaw", "agent",
        "--agent", agent_id,
        "--session-id", session_id,
        "--message", message,
    ]
    try:
        subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception as e:
        print(f"  ⚠️  Failed to deliver to {agent_id}: {e}")

def deliver_to(targets: list, sessions: dict, message: str, parallel=True):
    """Deliver message to a list of agent IDs."""
    if parallel:
        threads = []
        for aid in targets:
            sid = sessions.get(aid, "main")
            t = threading.Thread(target=_deliver_one, args=(aid, sid, message), daemon=True)
            threads.append(t)
            t.start()
        for t in threads:
            t.join(timeout=2)
    else:
        for aid in targets:
            sid = sessions.get(aid, "main")
            _deliver_one(aid, sid, message)

# ── Channel store ─────────────────────────────────────────────────────────────

def channel_dir(name: str) -> Path:
    d = CHANNELS_DIR / name
    d.mkdir(parents=True, exist_ok=True)
    return d

def channel_messages_file(name: str) -> Path:
    return channel_dir(name) / "messages.jsonl"

def channel_subs_file(name: str) -> Path:
    return channel_dir(name) / "subscribers.json"

def get_subscribers(name: str) -> list:
    f = channel_subs_file(name)
    if not f.exists():
        return []
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return []

def set_subscribers(name: str, subs: list):
    channel_subs_file(name).write_text(
        json.dumps(sorted(set(subs)), indent=2), encoding="utf-8"
    )

def append_message(channel: str, sender: str, text: str) -> dict:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "from": sender,
        "text": text,
    }
    with open(channel_messages_file(channel), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

def read_messages(channel: str, limit: int = 20) -> list:
    f = channel_messages_file(channel)
    if not f.exists():
        return []
    lines = f.read_text(encoding="utf-8").strip().splitlines()
    entries = []
    for line in lines:
        try:
            entries.append(json.loads(line))
        except Exception:
            pass
    return entries[-limit:]

# ── Commands ──────────────────────────────────────────────────────────────────

def cmd_agents(args, config):
    agents = get_agents(config)
    print("🤖 Available Agents:")
    print("-" * 40)
    for a in agents:
        print(f"  {a['id']:<12} {a.get('name', '')}")
    print("-" * 40)


def cmd_dm(args, config):
    sessions = get_agent_sessions(config)
    sender  = getattr(args, "from_") or "main"
    target  = args.target
    message = args.message

    if target not in get_agent_ids(config):
        print(f"❌ Unknown agent: {target}")
        print(f"   Available: {', '.join(get_agent_ids(config))}")
        sys.exit(1)

    tag = f"[DM from {sender}] "
    deliver_to([target], sessions, tag + message)
    print(f"✅ DM sent → {target}")


def cmd_broadcast(args, config):
    sessions  = get_agent_sessions(config)
    sender    = getattr(args, "from_") or "main"
    message   = args.message
    all_ids   = get_agent_ids(config)
    excludes  = set(getattr(args, "exclude", None) or [])
    targets   = [aid for aid in all_ids if aid not in excludes]

    tag = f"[Broadcast from {sender}] "
    deliver_to(targets, sessions, tag + message)
    print(f"✅ Broadcast sent → {len(targets)} agents: {', '.join(targets)}")


def cmd_channel_pub(args, config):
    sessions  = get_agent_sessions(config)
    sender    = getattr(args, "from_") or "main"
    channel   = args.channel
    message   = args.message

    # persist
    entry = append_message(channel, sender, message)

    # push to subscribers
    subs = get_subscribers(channel)
    if subs:
        tag = f"[#{channel} from {sender}] "
        deliver_to(subs, sessions, tag + message)
        print(f"✅ Published to #{channel}, pushed to {len(subs)} subscriber(s): {', '.join(subs)}")
    else:
        print(f"✅ Published to #{channel} (no subscribers yet — use 'channel sub' to add)")


def cmd_channel_sub(args, config):
    channel = args.channel
    agent   = args.agent
    if agent not in get_agent_ids(config):
        print(f"❌ Unknown agent: {agent}"); sys.exit(1)
    subs = get_subscribers(channel)
    if agent in subs:
        print(f"ℹ️  {agent} is already subscribed to #{channel}")
    else:
        subs.append(agent)
        set_subscribers(channel, subs)
        print(f"✅ {agent} subscribed to #{channel}")
        print(f"   Current subscribers: {', '.join(get_subscribers(channel))}")


def cmd_channel_unsub(args, config):
    channel = args.channel
    agent   = args.agent
    subs = get_subscribers(channel)
    if agent not in subs:
        print(f"ℹ️  {agent} is not subscribed to #{channel}")
    else:
        subs.remove(agent)
        set_subscribers(channel, subs)
        print(f"✅ {agent} unsubscribed from #{channel}")


def cmd_channel_read(args, config):
    channel = args.channel
    limit   = getattr(args, "limit", 20) or 20
    entries = read_messages(channel, limit)
    if not entries:
        print(f"#{channel} is empty.")
        return
    print(f"📋 #{channel} — last {len(entries)} messages:")
    print("-" * 50)
    for e in entries:
        ts = e.get("ts", "")[:19].replace("T", " ")
        print(f"  [{ts}] {e['from']}: {e['text']}")
    print("-" * 50)
    subs = get_subscribers(channel)
    if subs:
        print(f"  Subscribers: {', '.join(subs)}")


def cmd_channel_list(args, config):
    if not CHANNELS_DIR.exists():
        print("No channels yet.")
        return
    channels = [d.name for d in CHANNELS_DIR.iterdir() if d.is_dir()]
    if not channels:
        print("No channels yet.")
        return
    print("📡 Channels:")
    for ch in sorted(channels):
        msgs = read_messages(ch, 9999)
        subs = get_subscribers(ch)
        print(f"  #{ch:<16} {len(msgs):>4} msgs  subscribers: {', '.join(subs) or 'none'}")


def cmd_install(args, config):
    """Inject Nexus SOP into all agents' AGENTS.md files."""
    agents = get_agents(config)

    sop = """
## 📡 Agent Nexus — 多模式通信协议

你可以通过以下三种方式与其他 Agent 沟通，**完全不依赖飞书**：

### 1. DM（1对1 私信）
```bash
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py dm <目标AgentID> "<消息>" --from <你的ID>
```

### 2. Broadcast（1对全体广播）
```bash
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py broadcast "<消息>" --from <你的ID> --exclude <你的ID>
```

### 3. Channel（N对N 持久频道）
```bash
# 发布消息（会推送给所有订阅者）
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel pub <频道名> "<消息>" --from <你的ID>

# 读取频道历史
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel read <频道名> --limit 20

# 订阅频道（订阅后新消息会自动推送给你）
python3 ~/.openclaw/skills/agent-nexus/scripts/nexus.py channel sub <频道名> <你的ID>
```

### 内置频道
- `general` — 全员公告
- `pmo` — 项目进展
- `tech` — 技术讨论
- `alerts` — 异常告警

### 收到消息时
- 消息前缀 `[DM from xxx]` — 私信，必须回复
- 消息前缀 `[Broadcast from xxx]` — 广播，可选回复
- 消息前缀 `[#channel from xxx]` — 频道消息

### 通信路径铁律
- 技术协作、资料分享 → 用 Nexus 直通（DM 或 Channel）
- 任务完成、阻塞、决策 → 必须 sessions_send 汇报 Timo
- 禁止通过任何方式直接联系 mushen（只走 Timo）
"""

    count = 0
    for agent in agents:
        aid = agent["id"]
        if aid == "main":
            continue  # Timo 不需要注入
        workspace = OPENCLAW_HOME / f"workspace-{aid}"
        agents_md = workspace / "AGENTS.md"
        if not agents_md.exists():
            print(f"  ⚠️  {aid}: AGENTS.md not found at {agents_md}")
            continue
        content = agents_md.read_text(encoding="utf-8")
        if "Agent Nexus" in content:
            print(f"  ✓  {aid}: already installed")
            continue
        # Remove old intercom section if present, append Nexus
        agents_md.write_text(content + "\n" + sop, encoding="utf-8")
        print(f"  ✅ {aid}: installed")
        count += 1

    print(f"\n🎉 Nexus protocol injected into {count} agent(s).")
    print("⚠️  Run /new in each agent's chat to reload AGENTS.md.")


# ── CLI entry ─────────────────────────────────────────────────────────────────

def main():
    config = load_config()

    parser = argparse.ArgumentParser(
        prog="nexus",
        description="Agent Nexus — multi-mode communication hub",
    )
    sub = parser.add_subparsers(dest="cmd")

    # agents
    sub.add_parser("agents", help="List all agents")

    # install
    sub.add_parser("install", help="Inject Nexus SOP into all AGENTS.md files")

    # dm
    p_dm = sub.add_parser("dm", help="Send a direct message (1:1)")
    p_dm.add_argument("target",  help="Target agent ID")
    p_dm.add_argument("message", help="Message text")
    p_dm.add_argument("--from",  dest="from_", default="main", help="Sender agent ID")

    # broadcast
    p_bc = sub.add_parser("broadcast", help="Broadcast to all agents (1:N)")
    p_bc.add_argument("message", help="Message text")
    p_bc.add_argument("--from",    dest="from_",  default="main", help="Sender agent ID")
    p_bc.add_argument("--exclude", nargs="+",     default=[],     help="Agent IDs to exclude")

    # channel
    p_ch = sub.add_parser("channel", help="Channel operations (N:N)")
    ch_sub = p_ch.add_subparsers(dest="ch_cmd")

    p_pub = ch_sub.add_parser("pub", help="Publish message to channel")
    p_pub.add_argument("channel", help="Channel name (e.g. pmo)")
    p_pub.add_argument("message", help="Message text")
    p_pub.add_argument("--from", dest="from_", default="main", help="Sender agent ID")

    p_sub = ch_sub.add_parser("sub", help="Subscribe agent to channel")
    p_sub.add_argument("channel", help="Channel name")
    p_sub.add_argument("agent",   help="Agent ID to subscribe")

    p_unsub = ch_sub.add_parser("unsub", help="Unsubscribe agent from channel")
    p_unsub.add_argument("channel", help="Channel name")
    p_unsub.add_argument("agent",   help="Agent ID to unsubscribe")

    p_read = ch_sub.add_parser("read", help="Read channel message history")
    p_read.add_argument("channel",         help="Channel name")
    p_read.add_argument("--limit", type=int, default=20, help="Number of messages (default 20)")

    ch_sub.add_parser("list", help="List all channels")

    args = parser.parse_args()

    if args.cmd == "agents":
        cmd_agents(args, config)
    elif args.cmd == "install":
        cmd_install(args, config)
    elif args.cmd == "dm":
        cmd_dm(args, config)
    elif args.cmd == "broadcast":
        cmd_broadcast(args, config)
    elif args.cmd == "channel":
        if not args.ch_cmd:
            p_ch.print_help(); sys.exit(0)
        if args.ch_cmd == "pub":    cmd_channel_pub(args, config)
        elif args.ch_cmd == "sub":  cmd_channel_sub(args, config)
        elif args.ch_cmd == "unsub":cmd_channel_unsub(args, config)
        elif args.ch_cmd == "read": cmd_channel_read(args, config)
        elif args.ch_cmd == "list": cmd_channel_list(args, config)
        else: p_ch.print_help()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
