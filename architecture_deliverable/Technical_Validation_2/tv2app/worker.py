"""Worker entry point: stalled-job recovery at startup, then one job at a time (ADR-005)."""
import asyncio
import logging

from tv2app import config
from tv2app.jobs import app, recover_stalled_async


async def main():
    async with app.open_async():
        await recover_stalled_async()
        await app.run_worker_async(queues=["drawings", "maintenance"], concurrency=1,
                                   update_heartbeat_interval=5,
                                   stalled_worker_timeout=config.STALL_HEARTBEAT_S)

if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    asyncio.run(main())
