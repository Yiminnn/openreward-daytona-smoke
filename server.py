from __future__ import annotations

import os
from typing import Optional

from daytona import Daytona, DaytonaConfig
from openreward.environments import Environment, JSONObject, Server, Split, TextBlock, ToolOutput, tool
from pydantic import BaseModel, Field


class SmokeTask(BaseModel):
    id: str
    prompt: str
    expected: str


class BashParams(BaseModel, extra="forbid"):
    command: str
    timeout: Optional[float] = 30.0


class SubmitParams(BaseModel, extra="forbid"):
    observed: str = Field(description="The stdout observed from the bash command.")


TASKS = [
    {
        "id": "daytona-smoke-1",
        "prompt": (
            "Use the bash tool to print exactly `openreward-daytona-ok`, then submit "
            "the observed stdout with the submit tool."
        ),
        "expected": "openreward-daytona-ok",
    }
]


class DaytonaSmoke(Environment):
    def __init__(self, task_spec: JSONObject = {}, secrets: dict[str, str] = {}):
        super().__init__(task_spec)
        self.config = SmokeTask.model_validate(task_spec or TASKS[0])
        self.api_key = secrets.get("daytona_api_key") or os.getenv("DAYTONA_API_KEY")
        if not self.api_key:
            raise ValueError("Daytona API key must be provided as secret daytona_api_key or DAYTONA_API_KEY")
        self.sandbox = None

    @classmethod
    def list_tasks(cls, split: str) -> list[JSONObject]:
        if split != "test":
            raise ValueError(f"Unknown split: {split}")
        return TASKS

    @classmethod
    def list_splits(cls) -> list[Split]:
        return [Split(name="test", type="test")]

    def setup(self) -> None:
        self.sandbox = Daytona(DaytonaConfig(api_key=self.api_key)).create()

    def teardown(self) -> None:
        if self.sandbox is not None:
            self.sandbox.delete()
            self.sandbox = None

    def get_prompt(self) -> list[TextBlock]:
        return [TextBlock(text=self.config.prompt)]

    @tool
    def bash(self, params: BashParams) -> ToolOutput:
        if self.sandbox is None:
            raise RuntimeError("Daytona sandbox has not been created")
        response = self.sandbox.process.exec(params.command.strip())
        stdout = response.result if response.exit_code == 0 else ""
        stderr = response.result if response.exit_code != 0 else ""
        text = stdout or stderr or f"exit_code={response.exit_code}"
        return ToolOutput(
            blocks=[TextBlock(text=text)],
            metadata={"stdout": stdout, "stderr": stderr, "exit_code": response.exit_code},
            reward=0.0,
            finished=False,
        )

    @tool
    def submit(self, params: SubmitParams) -> ToolOutput:
        observed = params.observed.strip()
        passed = observed == self.config.expected
        return ToolOutput(
            blocks=[TextBlock(text="Correct!" if passed else f"Expected {self.config.expected!r}")],
            metadata={"observed": observed, "expected": self.config.expected},
            reward=1.0 if passed else 0.0,
            finished=True,
        )


if __name__ == "__main__":
    Server([DaytonaSmoke]).run()
