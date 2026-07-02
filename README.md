# MEGA FRIEND OS

> A universal operating system for civilizational progress — built to synchronize human achievement across time, space, and machines.

## What is this?

Mega Friend OS is a prototype of a **distributed progress system** — a platform where every action, every achievement, every step forward is recorded, synchronized, and preserved forever across multiple nodes.

Two virtual machines. One shared truth. Every record survives.

## Demo

- **VM1** records progress → pushes to Gitea
- **VM2** syncs → sees the same progress
- Delete is never permanent — history is always recoverable
- MIND panel: AI assistant connected to the purpose of the system

## Architecture

```
[VM1] ──RECORD──▶ [Gitea] ◀──SYNC── [VM2]
         ▲                              │
         └──────────────────────────────┘
```

- Each VM runs the same `ui.py` GUI (Tkinter, dark theme)
- Gitea acts as the single source of truth (self-hosted Git server)
- Progress is pushed via Gitea REST API (bypasses git mmap limitations in QEMU)
- Soft delete: entries are hidden, never erased — full history in git

## Stack

- Python 3 + Tkinter (GUI)
- QEMU (virtual machines with linked clone overlay disks)
- Gitea (self-hosted Git server)
- Gitea REST API (for pushing progress without git CLI)
- Ollama + phi3:mini (MIND / AI chat, optional)

## Run

```bash
# On each VM:
DISPLAY=:0 python /etc/megafriend/core/ui.py &
```

## Vision

Every civilization needs a memory. Mega Friend OS is that memory — a living record of progress that cannot be erased, cannot be lost, and grows with every node that joins.

This is version 0.0.1. The seed.

---

*Built by Alex (Kapradina777) with Claude — July 2026*
