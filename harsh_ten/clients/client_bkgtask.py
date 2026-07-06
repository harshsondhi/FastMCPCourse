from __future__ import annotations

import asyncio
from pathlib import Path

from fastmcp import Client

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "servers" / "server_bkgtasks.py"


def section(title: str) -> None:
    print(f"\n{'─' * 50}")
    print(title)
    print("─" * 50)
    
    
async def poll_until_done(client: Client, task_id: str) -> object:
    """Poll get_task_status until completed, then return get_task_result."""
    while True:
        status = await client.get_task_status(task_id)
        msg = getattr(status, "statusMessage", None) or ""
        print(f"  status={status.status!r} message={msg!r} pollInterval={status.pollInterval}ms")

        if status.status == "completed":
            return await client.get_task_result(task_id)
        if status.status in ("failed", "cancelled"):
            raise RuntimeError(f"task {task_id} ended with {status.status}")

        # pollInterval is milliseconds on the wire
        await asyncio.sleep(status.pollInterval / 1000)
        
        
async def main() -> None:
    print("=" * 60)
    print("S10: Background Tasks — task_id → poll → result")
    print("=" * 60)
    print("Watch STDERR: [TASK] progress lines while client polls\n")

    client = Client(SERVER)

    async with client:
        section("mode=optional — synchronous call (no task=)")
        sync = await client.call_tool("slow_counter", {"steps": 2})
        print(f"  sync result: {sync.data}")

        section("mode=optional — background call (task=True)")
        task = await client.call_tool("slow_counter", {"steps": 3}, task=True)
        print(f"  started task_id={task.task_id}")
        result = await poll_until_done(client, task.task_id)
        # get_task_result returns a dict-shaped CallTool payload
        text = result["content"][0]["text"] if isinstance(result, dict) else result
        print(f"  final result: {text}")

        section("mode=required — must use task=True")
        required = await client.call_tool("required_batch", {"items": 2}, task=True)
        print(f"  started task_id={required.task_id}")
        batch = await poll_until_done(client, required.task_id)
        print(f"  final payload: {batch.get('structuredContent') if isinstance(batch, dict) else batch}")

        print("""
  Key concepts:
    TaskConfig(mode=...)   — optional | required | forbidden
    call_tool(..., task=True) — returns ToolTask with .task_id immediately
    get_task_status        — working / completed / failed / cancelled
    get_task_result        — fetch the CallTool-shaped payload when done
    Progress()             — updates statusMessage between polls
        """)


if __name__ == "__main__":
    asyncio.run(main())            