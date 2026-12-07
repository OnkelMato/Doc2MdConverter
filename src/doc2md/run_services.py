"""Run the REST and HTTP MCP services together in a container."""

import signal
import subprocess
import sys
import time


SHUTDOWN_TIMEOUT_SECONDS = 10


def main() -> int:
    """Start both HTTP services and stop them together when either exits."""
    processes: list[subprocess.Popen[bytes]] = []
    received_signal: int | None = None

    def request_shutdown(signum: int, _frame: object) -> None:
        nonlocal received_signal
        received_signal = signum

    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)

    try:
        processes.append(subprocess.Popen([sys.executable, "-m", "doc2md"]))
        processes.append(
            subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "doc2md.mcp_server",
                    "--transport",
                    "streamable-http",
                    "--host",
                    "0.0.0.0",
                ]
            )
        )

        while received_signal is None:
            exited_process = next(
                (process for process in processes if process.poll() is not None),
                None,
            )
            if exited_process is not None:
                return exited_process.returncode or 1
            time.sleep(0.2)

        return 128 + received_signal
    finally:
        _stop_processes(processes)


def _stop_processes(processes: list[subprocess.Popen[bytes]]) -> None:
    """Terminate child services and force-kill any that miss the grace period."""
    running = [process for process in processes if process.poll() is None]
    for process in running:
        process.terminate()

    deadline = time.monotonic() + SHUTDOWN_TIMEOUT_SECONDS
    while running and time.monotonic() < deadline:
        running = [process for process in running if process.poll() is None]
        if running:
            time.sleep(0.1)

    for process in running:
        process.kill()
    for process in processes:
        process.wait()


if __name__ == "__main__":
    raise SystemExit(main())
