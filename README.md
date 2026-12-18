# agentconf-preflight

Agentic AI engineering, from first principles to production: the agent loop, MCP, identity, several
agents working together, gateways, evals and security. Every idea is explained in plain words, shown with
real output, and backed by code you can run, most of it without any model at all.

It started as groundwork for LFX AGNTCon + MCPCon Europe 2026 and follows the topics of that conference.
The protocols are current as of November 2026: MCP specification 2026-07-28 with Python SDK 2.x, and A2A 1.0.

## The path

Modules are in order. Nothing is explained with a word that an earlier module hasn't introduced.

| Module | The question it answers |
|---|---|
| [`a_setup`](a_setup/) | Can my machine call a model, and can I read the Python here without getting stuck? |
| [`b_agent_loop`](b_agent_loop/) | What *is* an agent, in code? (A loop you write.) |
| [`c_mcp_foundations`](c_mcp_foundations/) | How do tools move into a separate server any agent can use? |
| [`d_mcp_server`](d_mcp_server/) | How does that server run on its own, over HTTP? |
| [`e_stateless_mcp`](e_stateless_mcp/) | Why did MCP drop sessions, and how do tools still remember things? |
| [`f_mcp_extensions`](f_mcp_extensions/) | What if a tool needs to ask the user, or runs for an hour? |
| [`g_harness_and_skills`](g_harness_and_skills/) | What turns a bare loop into a good agent? And where does RAG fit now? |
| [`h_agent_identity`](h_agent_identity/) | Whose permission is the agent using, and how is it checked at every hop? |
| [`i_multi_agent`](i_multi_agent/) | When is one agent not enough, and how does one agent hire another (A2A)? |
| [`j_agent_gateway`](j_agent_gateway/) | How do auth, budgets and guardrails move out of the agent's code? |
| [`k_observability_evals`](k_observability_evals/) | How do I see what an agent did, and know when a change made it worse? |
| [`l_security_platform`](l_security_platform/) | How are agents attacked, and which defences hold when the model is fooled? |
| [`m_capstone`](m_capstone/) | What changed in the field, and can I build the whole thing myself? |

## Start here

```bash
cp .env.example .env                       # add your keys. .env is never committed
uv sync                                    # installs everything, for every module
uv run python a_setup/check_env.py         # which model provider will be used
uv run pytest -q                           # every test in every module. No model needed.
```

Then open [`a_setup/README.md`](a_setup/).

**No working model provider?** Almost everything still runs. Each demo has a `--scripted` or
`--offline` mode that uses a pretend model (`shared/fake_llm.py`) over the real tools, servers and
protocols. Only the live agent runs need a real model.

## How to work through one module

Every module has the same four parts: a `README.md`, one main explanation in `docs/`, code you run with
one command, and tests (`test_*.py`) that need no model. Work through them the same way every time:

1. **Open the module's `README.md`.** Read the question the module answers. That question is the point.
2. **Run first.** Run the commands under "Run", the ones without a model first. Look at the output
   before you read any explanation of it.
3. **Read the doc.** Each section starts with a label that says how to read it (next heading).
4. **Read the code** in the order the README's file table gives, as that table says. The Python doc
   ([`a_setup/docs/python-for-agents.md`](a_setup/docs/python-for-agents.md) §1) lists the lines you can
   skip in every file.
5. **Do the practice tasks** named under "Done when". The others are optional.
6. **Answer "Check yourself"** without scrolling up. Each question names the section that answers it.
   If an answer is shaky, read that one section again and nothing else.

Stop at the end of a numbered section, never in the middle of one.

## The five reading labels

Not everything deserves the same attention. Every doc section and every code file carries one label:

| Label | What you do | Why |
|---|---|---|
| **Study** | Read every line, slowly. Afterwards you can explain it without looking. | This is an idea that everything later depends on. |
| **Read** | Read once from top to bottom, for the idea. Don't memorize anything. | You need to have seen it. You don't need to reproduce it. |
| **Skim** | Let your eyes run over it. Stop only at the lines the text points to. | Long captured messages. The shape matters, not each field. |
| **Reference** | Don't read it now. Come back when you need it. | Word lists, tables of codes, traps. |
| **Do** | Run the command, look at the output, do the task. | Doing it once teaches more than reading it twice. |

Code files use two more. **Run** means run it first and look at the output, before you read it. **Run only**
means run it, read its output, and never open the file.

## What to learn when AI writes the code

An assistant can write a tool loop or an MCP server for you in seconds. So typing the code is not the
skill. These four things are, and this course is built around them:

1. **The ideas and the order of steps.** What the model sees, who runs the tool, where the result goes.
   [`MEMORIZE.md`](MEMORIZE.md) lists these for every module, next to what to look up and what to ignore.
2. **Reading code as a reviewer.** In any agent, you should find three things fast: what goes into
   `messages`, how the loop stops, and what each tool returns. Most real bugs are a missing turn limit, a
   tool that raises, a token passed on to the wrong service, or a tool that can do too much.
3. **Reading output.** A wire message, a trace, an eval report. When something breaks, the answer is in
   one of those, and an assistant can only help if you can show it the right one.
4. **Judgement.** When not to build an agent (module i). Which defence still holds when the model is
   fooled (module l). Whether a failed eval means a bad agent or a bad grader (module k).

Do not spend effort on syntax, exact field names or SDK method names. They change every few months,
and looking them up is what assistants and documentation are for. The Study label marks the small
part of each module that is worth holding in your head.

## Other names for the same things

Other tutorials and tools use different words for ideas you meet here. *(General knowledge of the field,
not taken from one source.)*

| You will read elsewhere | Here it is | Module |
|---|---|---|
| function calling, tool use | tool calling: the model asks, your code runs the function | b |
| ReAct (reason, act, observe) | the agent loop. The name comes from a 2022 paper. Tool calling is how it is done today | b |
| human in the loop | a person approves an action before it happens | f, g |
| context engineering | choosing everything the model is given, not only the wording of the prompt | g |
| grounding | putting real data into the context so the model answers from it | g |
| LLM-as-judge | a model that grades another model's answer | k |
| guardrails | checks on the text going into or out of the model | j, l |
| hallucination | the model states something as fact that it did not get from its context or its tools | b, k |

## Layout

```
shared/llm.py          the only file that names a model provider
shared/fake_llm.py     a pretend model for tests and offline demos
shared/background.py   start a server for the length of a `with` block
a_setup/ ... m_capstone/   one folder per module, in order
MEMORIZE.md            what to know by heart, what to look up, what to ignore
pyproject.toml         one uv project for everything
```

Every provider here speaks the OpenAI API shape, so switching provider changes three values (`base_url`,
`api_key`, model name) and no code. MCP splits the same way: a server never knows which model is on the
other end.
