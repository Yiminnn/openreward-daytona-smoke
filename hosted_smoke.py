from __future__ import annotations

import argparse
import json
import os
import traceback


EXPECTED = "openreward-daytona-ok"


def main() -> int:
    parser = argparse.ArgumentParser(description="Hosted OpenReward Daytona smoke.")
    parser.add_argument("--environment", default="yiminnn/benchlabs-daytona-smoke")
    parser.add_argument("--split", default="test")
    parser.add_argument("--task-index", type=int, default=0)
    parser.add_argument(
        "--no-session-secret",
        action="store_true",
        help="Do not pass DAYTONA_API_KEY as a session secret; rely on hosted deployment secrets.",
    )
    args = parser.parse_args()

    stage = "import"
    try:
        from openreward import OpenReward

        stage = "get_environment"
        client = OpenReward()
        env = client.environments.get(name=args.environment)

        stage = "list_splits"
        splits = env.list_splits()

        stage = "list_tasks"
        tasks = env.list_tasks(split=args.split)
        if args.task_index >= len(tasks):
            raise IndexError(f"task index {args.task_index} out of range for {len(tasks)} tasks")
        task = tasks[args.task_index]

        stage = "list_tools"
        tools = env.list_tools()
        tool_names = [getattr(tool, "name", None) or tool.get("name") for tool in tools]

        secrets = None
        if not args.no_session_secret and os.getenv("DAYTONA_API_KEY"):
            secrets = {"daytona_api_key": os.environ["DAYTONA_API_KEY"]}

        stage = "session"
        with env.session(task=task, secrets=secrets) as session:
            stage = "get_prompt"
            prompt = session.get_prompt()

            stage = "bash"
            bash_result = session.call_tool("bash", {"command": f"printf {EXPECTED}"})

            stage = "submit"
            submit_result = session.call_tool("submit", {"observed": bash_result.blocks[0].text})

        payload = {
            "status": "passed",
            "environment": args.environment,
            "split": args.split,
            "taskIndex": args.task_index,
            "splitCount": len(tasks),
            "splits": splits,
            "toolNames": tool_names,
            "prompt": prompt[0].text,
            "bashText": bash_result.blocks[0].text,
            "submitReward": submit_result.reward,
            "submitFinished": submit_result.finished,
            "sessionSecretPassed": bool(secrets),
        }
        print(json.dumps(payload, sort_keys=True))
        return 0 if submit_result.reward == 1.0 and submit_result.finished else 1
    except Exception as exc:  # noqa: BLE001 - diagnostic smoke must report the failing stage.
        print(
            json.dumps(
                {
                    "status": "failed",
                    "stage": stage,
                    "environment": args.environment,
                    "split": args.split,
                    "taskIndex": args.task_index,
                    "errorType": type(exc).__name__,
                    "error": str(exc),
                    "traceTail": traceback.format_exc().splitlines()[-6:],
                },
                sort_keys=True,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
