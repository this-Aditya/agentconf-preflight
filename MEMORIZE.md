# What to memorize, and what to leave

One page for the whole course. For each module, three lists:

- **Know by heart.** Ideas and a few lines you should be able to say or write without looking.
- **Look up.** Real things you will use, but should check every time. Names, spellings, codes.
- **Ignore.** Things you will see in output or code that you never need to learn.

The rule behind all of it: **memorize the ideas and the order of steps, look up the spelling.** Names
and fields change between providers and versions. Ideas don't.

---

## a. Setup, and one model call

**Know by heart**
- You send `model` and `messages`. You read the reply with `response.choices[0].message`.
- The reply has `content` (text) or `tool_calls` (requests). One of them is empty.
- `messages.append(message.model_dump(exclude_none=True))` puts the reply back into the conversation.
- The model remembers nothing. You resend the whole conversation every time.
- Temperature `0` for agents. About 4 characters per token.
- A thinking model's hidden reasoning counts against `max_tokens`. Too small a limit gives an empty reply.
- `stream=True` sends the reply in pieces. It is for a person watching, not for speed.
- `await` only inside `async def`. `asyncio.gather` runs things at the same time.

**Look up**
- Optional parameter names (`max_tokens`, `response_format`, ...) and their exact shapes.
- Model names. Run `a_setup/catalogue.py`, because names retire.

**Ignore**
- The full response dump: `logprobs`, `system_fingerprint`, `service_tier`, `id`, `created`.
- How the event loop works inside.

## b. The agent loop

**Know by heart**
- An agent is a loop you write: ask, run the tools it asks for, add the results, repeat until it answers.
- The model only asks. Your code runs everything.
- `arguments` arrive as JSON **text**: `json.loads(...)`.
- The three rules: the assistant message goes in first, every tool call gets one answer, the answer copies
  the call's `id` as `tool_call_id`.
- Always a `max_turns`. Tools return errors as text, never raise.

**Look up**
- Whether it is `tool_call_id` or `call_id`, and whether `name` is nested under `function`.
- The JSON Schema spelling of a tool's parameters.
- How a streamed tool call is put back together (doc §4, last part).

**Ignore**
- The Responses API, unless your provider only offers it.
- `reasoning_content` and other provider extras.

## c. MCP foundations

**Know by heart**
- MCP turns "N apps times M tools" integrations into "N plus M".
- It is JSON-RPC: `method`, `params`, `id`. A notification has no `id`.
- Tools are for the model, resources for the app, prompts for the user.
- No handshake. Every request carries its version and capabilities in `_meta`.
- `isError: true` means the tool ran and failed. A JSON-RPC `error` means the request was wrong.

**Look up**
- The exact `_meta` key names (`io.modelcontextprotocol/...`) and error code numbers.
- Python uses `input_schema` and `is_error`. The wire uses `inputSchema` and `isError`.

**Ignore**
- Any tutorial using `FastMCP` or `initialize`. It is out of date.

## d. MCP over HTTP

**Know by heart**
- One JSON-RPC message is one POST to one URL.
- `MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name` repeat the body, so proxies can route without reading it.
- Raise `ToolError` for failures the model should read.
- Local servers listen on `127.0.0.1` and check `Origin`.
- Test a server in-process with `Client(mcp)`.

**Look up**
- Which HTTP status goes with which error. The `Mcp-Param-*` rules.

**Ignore**
- How SSE is formatted. The SDK writes and reads it.

## e. Stateless MCP

**Know by heart**
- No sessions, so any request can reach any server copy behind a plain load balancer.
- A tool that must remember something returns a **handle** (a random id), and keeps the data in a shared store.
- Data kept in one process's memory breaks as soon as there are two copies.

**Look up**
- `ttlMs` and `cacheScope` rules.

**Ignore**
- How the old `initialize` handshake worked, beyond recognising it.

## f. Asking the user, long jobs, UI

**Know by heart**
- MRTR: the server replies `input_required`, and the client retries the same call with the answer.
- The model never answers on the human's behalf.
- Long jobs use Tasks (a job id you poll). Apps send a small web page.

**Look up**
- `Elicit`, `Resolve` and `elicitation_callback` details. The Tasks message names.

**Ignore**
- The contents of `requestState`. It is sealed on purpose.

## g. Harness, Skills, context, retrieval

**Know by heart**
- A harness decides what goes into the context, which tools are offered, what needs approval, and what
  happens when the context fills up.
- Every tool description costs tokens on every turn.
- A Skill loads in three levels: a summary always, the instructions when needed, the files only if pointed to.
- `AGENTS.md` is always loaded, so keep it short.
- Retrieval moved from "search once, paste" (classic RAG) to "search as a tool inside the loop".

**Look up**
- The `SKILL.md` header rules. BM25 and embedding details.

**Ignore**
- Vector database products. Learn one when a project needs it.

## h. Identity

**Know by heart**
- A token is a key card: it names the **user**, the **audience** (which server) and the **scopes** (what it allows), and it expires.
- `401` means "get a valid token". `403` means "your token is real, but not allowed here".
- A server never forwards the user's token. It exchanges it for a narrower one with a new audience.
- PKCE makes a stolen login code useless.

**Look up**
- OAuth parameter names, JWT claim names, RFC numbers.

**Ignore**
- How RSA signatures work inside.

## i. Several agents

**Know by heart**
- Start with the simplest thing. Often it is not an agent at all.
- The shapes: router, fan-out, supervisor and workers, evaluator loop. Each has a typical failure.
- MCP connects an agent to tools. A2A connects an agent to another agent.
- A2A: discover the Agent Card, send a message, get back a message or a task.

**Look up**
- A2A field names and task states. The Agent Card fields.

**Ignore**
- Graph-framework vocabulary, unless you use one.

## j. Gateway

**Know by heart**
- A gateway moves auth, keys, tool rules, guardrails and budgets out of the agent and into one config.
- Tool filtering beats a regex guard, because rewording an attack doesn't bring a hidden tool back.
- A guard on tool results must include `toolOutput` in its scope.

**Look up**
- agentgateway's YAML keys and CEL rule syntax.

**Ignore**
- All the Python in this module. It is the workshop's code.

## k. Observability and evals

**Know by heart**
- A trace is one run. A span is one step. Spans share a trace id.
- Evals are a golden set plus graders plus a regression report.
- Use code graders first. A model judge only for what code can't check.
- Real models are flaky: measure pass rates over repeated runs.
- Every bug becomes a new eval case.

**Look up**
- The `gen_ai.*` attribute names. They are still marked "Development" and can change.

**Ignore**
- OpenTelemetry SDK setup details. Copy them from `traced_agent.py`.

## l. Security

**Know by heart**
- Whatever the agent reads, an attacker may have written.
- The lethal trifecta: private data, untrusted content and a way to send data out, in one agent.
- The further a defence is from the model's judgement, the more you can trust it.
- You can't spot an attack from the agent's answer. It can look perfectly normal.

**Look up**
- The OWASP list's exact entries and numbers.

**Ignore**
- Lists of attack phrasings. They change constantly, and regex guards chase them.
