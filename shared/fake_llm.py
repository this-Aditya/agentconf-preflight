"""
fake_llm.py: a pretend model that replies from a script you write.

WHY THIS EXISTS
    A real model is slow, costs money, needs a network (and for KCL a VPN), and
    never answers the same way twice. None of that is what you want when you
    check that YOUR code is right. So tests swap the real client for this one.

    It has the same shape as the OpenAI client:
        client.chat.completions.create(model=..., messages=..., tools=...)
    and it returns real `openai` response objects. Your loop cannot tell the
    difference, which is the point.

HOW TO USE IT
    from shared.fake_llm import FakeLLM, text, tool_call

    fake = FakeLLM([
        tool_call("read_file", {"path": "README.md"}),   # turn 1: ask for a tool
        text("The README says hello."),                  # turn 2: answer
    ])
    answer = run_agent(fake, "What does the README say?")
    fake.requests      # every request your code sent, to check in a test

    A reply can also be a function. It gets the messages sent so far and
    returns a reply, so the fake can react to what your tools returned:

        def turn2(messages):
            return text("found it") if "hello" in messages[-1]["content"] else text("nothing")

    Use AsyncFakeLLM where the code uses `await client.chat.completions.create(...)`.

This is a standard testing technique (a "test double"). Real agent teams use it
for exactly this: test the plumbing without paying for, or depending on, a model.
"""

from __future__ import annotations

import asyncio
import copy
import json
import time
from itertools import count
from typing import Any, Callable

from openai.types.chat import ChatCompletion

_ids = count(1)

Reply = dict | Callable[[list], dict]


def text(content: str) -> dict:
    """A reply that is plain text: the model is done and answers."""
    return {"content": content, "tool_calls": None}


def tool_call(name: str, arguments: dict, call_id: str | None = None) -> dict:
    """A reply that asks for ONE tool."""
    return tool_calls([(name, arguments, call_id)])


def tool_calls(calls: list[tuple]) -> dict:
    """A reply that asks for several tools at once: [(name, arguments), ...]."""
    out = []
    for c in calls:
        name, arguments = c[0], c[1]
        call_id = c[2] if len(c) > 2 and c[2] else f"call_fake_{next(_ids)}"
        # `arguments` is a JSON STRING in real replies, so it is one here too.
        out.append({"id": call_id, "type": "function",
                    "function": {"name": name, "arguments": json.dumps(arguments)}})
    return {"content": None, "tool_calls": out}


def raw_arguments(name: str, arguments_text: str) -> dict:
    """A tool call whose arguments are exactly this text, even if it is not valid JSON."""
    return {"content": None, "tool_calls": [{
        "id": f"call_fake_{next(_ids)}", "type": "function",
        "function": {"name": name, "arguments": arguments_text}}]}


def _estimate_tokens(obj: Any) -> int:
    # A rough guess (about 4 characters per token). Real providers count exactly.
    return max(1, len(json.dumps(obj, default=str)) // 4)


class _Script:
    def __init__(self, replies: list[Reply]):
        self.replies = list(replies)
        self.requests: list[dict] = []

    def next_completion(self, kwargs: dict) -> ChatCompletion:
        # Keep a deep copy, so later changes to `messages` don't rewrite history.
        self.requests.append(copy.deepcopy(kwargs))
        if not self.replies:
            raise AssertionError(
                "FakeLLM ran out of scripted replies: your code asked the model "
                f"{len(self.requests)} times, but the script only had "
                f"{len(self.requests) - 1}. Is your loop missing an exit?")
        reply = self.replies.pop(0)
        if callable(reply):
            reply = reply(kwargs.get("messages", []))
        wants_tools = bool(reply.get("tool_calls"))
        return ChatCompletion.model_validate({
            "id": f"chatcmpl-fake-{next(_ids)}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": kwargs.get("model", "fake-model"),
            "choices": [{
                "index": 0,
                "finish_reason": "tool_calls" if wants_tools else "stop",
                "message": {"role": "assistant", **reply},
            }],
            "usage": {
                "prompt_tokens": _estimate_tokens(kwargs.get("messages", []))
                + _estimate_tokens(kwargs.get("tools", [])),
                "completion_tokens": _estimate_tokens(reply),
                "total_tokens": 0,
            },
        })


class _Completions:
    def __init__(self, script: _Script):
        self._script = script

    def create(self, **kwargs) -> ChatCompletion:
        return self._script.next_completion(kwargs)


class _AsyncCompletions(_Completions):
    def __init__(self, script: _Script, latency: float = 0.0):
        super().__init__(script)
        self._latency = latency

    async def create(self, **kwargs) -> ChatCompletion:  # same, but awaitable
        completion = self._script.next_completion(kwargs)
        if self._latency:
            await asyncio.sleep(self._latency)   # pretend the network takes this long
        return completion


class _Chat:
    def __init__(self, completions):
        self.completions = completions


class FakeLLM:
    """Stands in for `OpenAI(...)`. Replies come from `replies`, in order."""

    def __init__(self, replies: list[Reply]):
        self._script = _Script(replies)
        self.chat = _Chat(_Completions(self._script))

    @property
    def requests(self) -> list[dict]:
        """Every request your code sent, as the keyword arguments of create()."""
        return self._script.requests

    @property
    def unused_replies(self) -> int:
        return len(self._script.replies)


class AsyncFakeLLM(FakeLLM):
    """Stands in for `AsyncOpenAI(...)`: create() must be awaited.

    `latency` makes every reply take that many seconds, like a real model, so
    you can see the difference between one-after-another and asyncio.gather.
    """

    def __init__(self, replies: list[Reply], latency: float = 0.0):
        super().__init__(replies)
        self.chat = _Chat(_AsyncCompletions(self._script, latency))
