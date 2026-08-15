#!/usr/bin/env python3
"""Generate Building AI Agents revision notes PDF."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, PageBreak, Spacer

from pdf_common import (
    MARGIN,
    make_styles,
    P,
    code_block,
    diagram_block,
    intuition,
    recite,
    make_table,
    cover,
    make_header_footer,
)


def build():
    styles = make_styles()
    out = Path("/workspace/notes/AI_Agents_Building_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="Building AI Agents Revision Notes",
        author="Interview Prep 2026",
    )
    story = []
    cover(
        story,
        styles,
        "BUILDING AI AGENTS<br/>REVISION NOTES",
        "YouTube learning track · Definitions · Intuition · Examples",
        "Loop | Tools | ReAct | Memory | RAG | Multi-agent | MCP | Guardrails",
        "Study sheet for building agents: what each idea is, why it exists, "
        "and a concrete example you can recite.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "How to use this sheet",
        "1. Agent vs Chatbot vs Workflow",
        "2. LLM Primitives You Must Know",
        "3. Prompting for Agents",
        "4. Tool / Function Calling",
        "5. The Agent Loop",
        "6. ReAct Pattern",
        "7. Planning and Task Decomposition",
        "8. Memory",
        "9. RAG for Agents",
        "10. Structured Output",
        "11. Multi-Agent Patterns",
        "12. Frameworks (map, do not memorize APIs)",
        "13. MCP — Model Context Protocol",
        "14. Guardrails, Evaluation, Tracing",
        "15. Production: Cost, Retries, HITL",
        "16. Mini End-to-End Example",
        "17. Recite Bank",
        "18. Topic checklist (remember list)",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ===== HOW TO USE =====
    story.append(P("How to use this sheet", styles["h1"]))
    story.append(P(
        "YouTube courses on agents (OpenAI, Anthropic, LangChain/LangGraph, CrewAI, "
        "Andrew Ng-style agentic courses) all teach the same core loop with different "
        "product names. This PDF is the <b>shared vocabulary</b>. When a video says "
        "“function calling”, “tools”, or “skills”, they mean the same idea: the model "
        "chooses an action the host program can run.",
        styles["body"],
    ))
    story.append(P(
        "As you watch more videos, paste extra points. They get merged here with "
        "definition, intuition, need, and example — same style as the Java/DSA notes.",
        styles["body"],
    ))

    # ===== 1 =====
    story.append(P("1. Agent vs Chatbot vs Workflow", styles["h1"]))
    story.append(P(
        "<b>Definition — LLM chatbot:</b> one model call (or a short chat) that answers "
        "from its training knowledge plus the conversation. It does not take actions "
        "in the outside world unless you, the user, do them.",
        styles["body"],
    ))
    story.append(P(
        "<b>Definition — workflow / chain:</b> a <b>fixed</b> graph you designed: "
        "step A always then step B. The model may fill slots, but the path is predetermined.",
        styles["body"],
    ))
    story.append(P(
        "<b>Definition — AI agent:</b> a system where an LLM <b>chooses</b> the next action "
        "(call a tool, ask the user, stop) using observations, then repeats until the goal "
        "is done or a limit is hit. Autonomy is the difference — not “it uses GPT”.",
        styles["body"],
    ))
    story.append(diagram_block("""
CHATBOT                         WORKFLOW                      AGENT
user -> LLM -> text             user -> step1 -> step2        user goal
                                (always the same path)        loop:
                                                                think
                                                                pick tool OR reply
                                                                observe result
                                                              until done / max steps
""".strip("\n"), styles))
    story.append(intuition(
        "A chatbot talks. A workflow is a recipe. An agent is a junior intern with tools: "
        "you give a goal, they decide which tool to use next based on what just happened.",
        styles,
    ))
    story.append(P("Example", styles["h2"]))
    story.append(P(
        "<b>Goal:</b> “What’s the weather in Pune and should I carry an umbrella?”<br/>"
        "<b>Chatbot:</b> guesses from training data (often stale or wrong).<br/>"
        "<b>Workflow:</b> always call weather API then always summarize — even if the city is missing.<br/>"
        "<b>Agent:</b> if city missing, ask user; else call weather tool; then reason about rain; then answer.",
        styles["body"],
    ))
    story.append(recite(
        "An agent is an LLM in a loop that can use tools. A chain is a fixed pipeline. "
        "If the model cannot choose the next action, it is not an agent.",
        styles,
    ))

    # ===== 2 =====
    story.append(P("2. LLM Primitives You Must Know", styles["h1"]))
    story.append(make_table(
        ["Term", "Definition", "Why agents care"],
        [
            ["Token", "A chunk of text the model reads/writes (not always a word).",
             "Context window and cost are counted in tokens."],
            ["Context window", "Max tokens of input + output the model can see at once.",
             "History + tool results must fit or you must summarize."],
            ["System prompt", "Hidden instructions that set role, tools, and rules.",
             "This is the agent’s job description."],
            ["Temperature", "Randomness of sampling. 0 ≈ greedy/deterministic.",
             "Use low for tools/JSON; higher for brainstorming."],
            ["Hallucination", "Fluent but false statement presented as fact.",
             "Why we force tools for live data and citations."],
            ["Latency", "Time until a useful response (first token or full).",
             "Each tool round-trip multiplies wait time."],
        ],
        styles,
        col_widths=[1.15 * inch, 2.55 * inch, 2.55 * inch],
    ))
    story.append(intuition(
        "The model has no live internet and no memory of yesterday unless you put it in "
        "the prompt or a database. Tools and memory exist because the raw LLM is a "
        "stateless next-token machine.",
        styles,
    ))
    story.append(P(
        "<b>Example — context overflow:</b> a 20-turn support chat plus three PDF dumps "
        "exceeds the window. The agent must summarize old turns, retrieve only relevant "
        "chunks (RAG), or drop low-value messages. Otherwise the API errors or silently "
        "truncates the oldest tokens (implementation-dependent).",
        styles["body"],
    ))
    story.append(recite(
        "An LLM predicts the next token. Agents add a host program: prompts, tools, "
        "memory, and a loop. Tokens, window size, and temperature are the knobs.",
        styles,
    ))

    # ===== 3 =====
    story.append(P("3. Prompting for Agents", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> the text you send (system + developer + user + tool results) "
        "that shapes behavior. For agents, prompts are not “be nice”; they specify "
        "<b>goal, tools, stop conditions, output format, and safety</b>.",
        styles["body"],
    ))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "Without a clear contract the model invents tools, loops forever, or answers "
        "when it should have called an API. Prompting is cheaper than fine-tuning for "
        "most product agents.",
        styles["body"],
    ))
    story.append(P("Example — bad vs good system prompt", styles["h2"]))
    story.append(code_block("""
# Weak
You are a helpful assistant.

# Stronger agent contract
You are a support agent for ShopCo.
Tools: search_orders(order_id), refund(order_id, reason).
Rules:
- Never refund without search_orders first.
- If order_id is missing, ask one clarifying question.
- After a tool error, retry once; then explain to the user.
- Final user-facing answer: short, no raw JSON dumps.
Stop when the user is unblocked or you cannot proceed.
""".strip("\n"), styles))
    story.append(intuition(
        "Treat the system prompt like an onboarding doc for a new hire: tools, policies, "
        "and when to escalate — not a personality slogan.",
        styles,
    ))

    # ===== 4 =====
    story.append(P("4. Tool / Function Calling", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> you describe functions (name, JSON schema for arguments) to "
        "the model. The model does <b>not</b> execute them. It returns a structured "
        "<i>tool call</i>. Your code runs the function, then you send the result back "
        "as a tool message and the model continues.",
        styles["body"],
    ))
    story.append(diagram_block("""
You  -->  LLM  -->  {name: "get_weather", args: {city: "Pune"}}
                      |
                      v
                   YOUR CODE runs get_weather("Pune")
                      |
                      v
You  -->  LLM  (+ tool result: "28C, rain")  -->  final text to user
""".strip("\n"), styles))
    story.append(intuition(
        "Function calling is a USB port. The model picks which device to plug in and "
        "with which JSON. Your runtime is the only thing that actually talks to APIs, "
        "files, or databases. Never let the model ‘pretend’ it called a tool.",
        styles,
    ))
    story.append(P("Example — Python-style host loop (simplified)", styles["h2"]))
    story.append(code_block("""
tools = [{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "Live weather for a city",
    "parameters": {
      "type": "object",
      "properties": {"city": {"type": "string"}},
      "required": ["city"]
    }
  }
}]

def get_weather(city: str) -> str:
    return f"{city}: 28C, showers this evening"

# Pseudocode of one round
response = client.chat(messages, tools=tools)
if response.tool_calls:
    call = response.tool_calls[0]
    result = get_weather(**call.args)
    messages.append(tool_message(call.id, result))
    response = client.chat(messages, tools=tools)  # second LLM call
print(response.text)  # "Carry an umbrella in Pune tonight."
""".strip("\n"), styles))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Model invents a tool name you did not register → reject and remind in the next turn.<br/>"
        "• Arguments fail schema validation → return an error string as the tool result; do not crash the loop.<br/>"
        "• Side-effect tools (email, refund, delete) need confirmation or a human-in-the-loop.<br/>"
        "• Tool results are untrusted data. They can contain prompt-injection text from websites/files.",
        styles["body"],
    ))
    story.append(recite(
        "The model proposes a function name and JSON args. Host code executes. Result "
        "goes back into the conversation. That round-trip is tool calling.",
        styles,
    ))

    # ===== 5 =====
    story.append(P("5. The Agent Loop", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> a while-loop in <b>your</b> program: send messages → model "
        "returns either a final answer or tool calls → execute tools → append observations "
        "→ repeat until stop.",
        styles["body"],
    ))
    story.append(diagram_block("""
                    +------------------+
                    |  messages / goal |
                    +--------+---------+
                             v
                    +--------+---------+
             +----->|   LLM inference  |<-----+
             |      +--------+---------+      |
             |               |                |
             |         tool calls?            |
             |          /        \\            |
             |        yes         no          |
             |         |           |          |
             |   run tools    return answer   |
             |   append results   STOP        |
             |         |                      |
             +---------+    (max_steps guard) +
""".strip("\n"), styles))
    story.append(P(
        "<b>Need:</b> one LLM call cannot search, then calculate, then write an email. "
        "The loop is how multi-step work happens. <b>max_steps</b>, timeouts, and spend "
        "caps prevent infinite loops and bill shock.",
        styles["body"],
    ))
    story.append(P("Example — stop conditions", styles["h2"]))
    story.append(P(
        "1) Model returns no tool calls (final message).<br/>"
        "2) max_steps = 8 reached → tell user you need more info.<br/>"
        "3) User cancelled.<br/>"
        "4) Policy: refund tool requires manager approval → pause for HITL.",
        styles["body"],
    ))
    story.append(recite(
        "You own the loop. The LLM only votes for the next action. Always cap steps, "
        "time, and money.",
        styles,
    ))

    # ===== 6 =====
    story.append(P("6. ReAct Pattern", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> ReAct = <b>Rea</b>son + <b>Act</b>. The model writes a short "
        "thought (why), then an action (tool + args), then you return an observation, "
        "and it continues. Classic paper format: Thought / Action / Observation traces.",
        styles["body"],
    ))
    story.append(P("Example trace", styles["h2"]))
    story.append(code_block("""
User: How many GitHub stars does langgraph have, roughly?

Thought: I need live data, not memory.
Action: web_search("langgraph github stars")
Observation: Official repo shows ~10k+ stars (example number).

Thought: I should also confirm the org name.
Action: web_search("langgraph langchain-ai github")
Observation: github.com/langchain-ai/langgraph

Thought: Enough to answer.
Final: LangGraph lives under langchain-ai; star count is on the repo page (cite link).
""".strip("\n"), styles))
    story.append(intuition(
        "ReAct is rubber-duck debugging with tools. The ‘Thought’ line is for the model "
        "(and for you when debugging). Users usually only see the Final answer.",
        styles,
    ))
    story.append(P(
        "Modern APIs often hide the thought as internal reasoning or a dedicated "
        "reasoning channel; the <b>pattern</b> is still: reason, act, observe, repeat.",
        styles["body"],
    ))
    story.append(recite(
        "ReAct interleaves reasoning traces with tool actions and observations until "
        "the model produces a final answer.",
        styles,
    ))

    # ===== 7 =====
    story.append(P("7. Planning and Task Decomposition", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> split a big goal into ordered subtasks before (or while) acting. "
        "A <b>planner</b> may emit a checklist; a <b>worker</b> executes one item; a "
        "<b>replanner</b> updates the list after observations.",
        styles["body"],
    ))
    story.append(make_table(
        ["Style", "What happens", "Use when"],
        [
            ["ReAct only", "Pick one next tool each time.", "Short tasks, unknown path."],
            ["Plan-then-execute", "Write full plan, then run steps.", "Clear multi-step jobs."],
            ["Plan-and-replan", "Plan, execute, revise plan.", "Tools fail or facts change."],
        ],
        styles,
        col_widths=[1.5 * inch, 2.4 * inch, 2.35 * inch],
    ))
    story.append(P("Example", styles["h2"]))
    story.append(P(
        "Goal: “Write a weekly competitor brief.” Plan: (1) list competitors from a "
        "config file, (2) fetch each homepage/changelog, (3) cluster themes, (4) draft "
        "markdown, (5) ask human to approve send. If step 2 404s, replan: skip that "
        "competitor and note the gap.",
        styles["body"],
    ))
    story.append(intuition(
        "Planning is GPS with traffic updates. A frozen plan is a workflow. Replanning "
        "is what makes it agentic when the world changes.",
        styles,
    ))

    # ===== 8 =====
    story.append(P("8. Memory", styles["h1"]))
    story.append(P(
        "The model is stateless between API calls unless you resend text. “Memory” is "
        "<b>your storage</b> plus what you inject into the next prompt.",
        styles["body"],
    ))
    story.append(make_table(
        ["Kind", "Definition", "Example"],
        [
            ["Scratchpad", "Tool traces in the current run.", "ReAct Thought/Observation."],
            ["Short-term", "Recent chat turns in the window.", "Last 10 messages."],
            ["Working summary", "Compressed older chat.", "“User prefers IST and bullet answers.”"],
            ["Long-term", "DB/vector store across sessions.", "“Manav’s GitHub is manxv7.”"],
            ["Entity / profile", "Structured facts, not raw chat.", "JSON user preferences."],
        ],
        styles,
        col_widths=[1.25 * inch, 2.5 * inch, 2.5 * inch],
    ))
    story.append(code_block("""
# Long-term memory write (after a turn)
memory.save(user_id="u1", fact="Prefers C++ for DSA notes, Java for backend.")

# Long-term memory read (before next LLM call)
facts = memory.search(user_id="u1", query=user_message, k=5)
system += "\\nKnown facts:\\n" + "\\n".join(facts)
""".strip("\n"), styles))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Storing raw secrets in memory dumps them into future prompts.<br/>"
        "• Unbounded history → token blow-up. Summarize or retrieve.<br/>"
        "• Wrong retrieved memory is worse than none (confident but stale preference).",
        styles["body"],
    ))
    story.append(recite(
        "Memory is storage you control. Short-term is the context window; long-term is "
        "a database you search and paste back into the prompt.",
        styles,
    ))

    # ===== 9 =====
    story.append(P("9. RAG for Agents", styles["h1"]))
    story.append(P(
        "<b>Definition — RAG (Retrieval-Augmented Generation):</b> before (or during) "
        "generation, fetch relevant documents from a knowledge base, then condition "
        "the LLM on those snippets so answers cite your data instead of parametric memory.",
        styles["body"],
    ))
    story.append(diagram_block("""
docs --> chunk --> embed --> vector DB
user query --> embed --> nearest chunks --> prompt + chunks --> LLM answer
                              ^
                              agent may also *choose* to retrieve as a tool
""".strip("\n"), styles))
    story.append(P(
        "<b>Agent + RAG:</b> retrieval is often a <b>tool</b> (<font face='Courier'>search_docs(query)</font>) "
        "the agent calls when it needs company knowledge — not always a mandatory first step. "
        "That is more flexible than a rigid “always retrieve then answer” chain.",
        styles["body"],
    ))
    story.append(P("Example", styles["h2"]))
    story.append(P(
        "User: “What’s our refund window for electronics?” The agent calls "
        "<font face='Courier'>search_docs(\"electronics refund window\")</font>, "
        "gets “14 days from delivery, section 4.2”, and answers with that citation. "
        "Without RAG it might invent “30 days”.",
        styles["body"],
    ))
    story.append(intuition(
        "RAG is an open-book exam. Embeddings find similar paragraphs; they are not "
        "magic truth. Bad chunking (splitting a table in half) → bad answers.",
        styles,
    ))
    story.append(P(
        "<b>Need-to-know terms:</b> embedding (vector for a text), chunking (split docs), "
        "top-k (how many neighbors), hybrid search (keyword + vector), reranker "
        "(second model that scores chunks).",
        styles["body"],
    ))

    # ===== 10 =====
    story.append(P("10. Structured Output", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> force the model to emit JSON (or a schema) the program can "
        "parse — not free prose — when the next step is code.",
        styles["body"],
    ))
    story.append(code_block("""
# Schema the model must satisfy
{"type": "object", "properties": {
   "city": {"type": "string"},
   "carry_umbrella": {"type": "boolean"},
   "reason": {"type": "string"}
}, "required": ["city", "carry_umbrella", "reason"]}

# Valid instance
{"city": "Pune", "carry_umbrella": true,
 "reason": "Showers this evening per weather tool"}
""".strip("\n"), styles))
    story.append(intuition(
        "If a computer must act on the answer, do not parse English with regex. Use "
        "JSON schema / tool args / constrained decoding.",
        styles,
    ))
    story.append(recite(
        "Structured output is a contract: the LLM fills a schema so your code can run "
        "without guessing from prose.",
        styles,
    ))

    # ===== 11 =====
    story.append(P("11. Multi-Agent Patterns", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> more than one LLM role (often separate prompts, sometimes "
        "separate models) collaborating. This is still just loops + messages; “agents” "
        "are personas with different tools.",
        styles["body"],
    ))
    story.append(make_table(
        ["Pattern", "Definition", "Example"],
        [
            ["Router", "One classifier sends work to a specialist.",
             "Billing vs tech-support prompt."],
            ["Supervisor", "Boss agent delegates to workers.",
             "Researcher + writer + critic."],
            ["Handoff", "Agent A transfers the thread to B.",
             "Triage bot → human or refund bot."],
            ["Debate / critic", "Second agent attacks the first draft.",
             "Code agent + review agent."],
            ["Parallel swarm", "Many workers, merge results.",
             "Summarize 10 URLs at once."],
        ],
        styles,
        col_widths=[1.2 * inch, 2.55 * inch, 2.5 * inch],
    ))
    story.append(P(
        "<b>Need:</b> one giant prompt with every tool is hard to steer. Splitting roles "
        "reduces tool confusion — at the cost of more tokens and latency. Start with "
        "<b>one</b> agent; split only when a role is clearly failing.",
        styles["body"],
    ))
    story.append(intuition(
        "Multi-agent is microservices for prompts. More services means more network "
        "(tokens) and more failure modes. Do not spawn a ‘team’ for a weather lookup.",
        styles,
    ))

    # ===== 12 =====
    story.append(P("12. Frameworks (map, do not memorize APIs)", styles["h1"]))
    story.append(P(
        "YouTube tutorials jump between libraries. Map them onto the primitives above.",
        styles["body"],
    ))
    story.append(make_table(
        ["Name", "What it emphasizes", "Mental model"],
        [
            ["Raw API + your loop", "Full control.", "Best for learning."],
            ["LangChain", "Integrations, tools, RAG pieces.", "Lego bricks."],
            ["LangGraph", "Explicit state machine / graph.", "Workflow + agent nodes."],
            ["OpenAI Agents SDK", "Agents, handoffs, tracing.", "Hosted-style loop."],
            ["CrewAI", "Roles, crews, tasks.", "Supervisor + workers."],
            ["AutoGen / AG2", "Multi-agent conversations.", "Chat between roles."],
            ["LlamaIndex", "Data + RAG agents.", "Knowledge-first."],
        ],
        styles,
        col_widths=[1.45 * inch, 2.4 * inch, 2.4 * inch],
    ))
    story.append(recite(
        "Frameworks wrap the same loop: state, tools, model, stop conditions. If you "
        "can write the loop yourself, any library is just syntax.",
        styles,
    ))

    # ===== 13 =====
    story.append(P("13. MCP — Model Context Protocol", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> an open protocol so hosts (Cursor, Claude Desktop, custom "
        "apps) can talk to <b>MCP servers</b> that expose tools, resources, and prompts "
        "in a standard way — like USB-C for tool plugins instead of a custom function "
        "schema per app.",
        styles["body"],
    ))
    story.append(diagram_block("""
  Agent host (Cursor / your app)
           |
           |  MCP (JSON-RPC over stdio/HTTP)
           v
  MCP server  -->  tools (e.g. github, browser, db)
              -->  resources (files, schemas)
              -->  prompts (reusable templates)
""".strip("\n"), styles))
    story.append(P("Example", styles["h2"]))
    story.append(P(
        "A GitHub MCP server exposes <font face='Courier'>list_prs</font> and "
        "<font face='Courier'>get_file</font>. Any MCP-capable host can use that server "
        "without rewriting LangChain tool wrappers. Your agent still must decide "
        "<i>when</i> to call those tools.",
        styles["body"],
    ))
    story.append(intuition(
        "MCP standardizes the plug. It does not replace prompting, the loop, or safety. "
        "A dangerous tool over MCP is still dangerous.",
        styles,
    ))
    story.append(recite(
        "MCP is a standard interface for tools/resources. The host is the agent runtime; "
        "the server is the tool provider.",
        styles,
    ))

    # ===== 14 =====
    story.append(P("14. Guardrails, Evaluation, Tracing", styles["h1"]))
    story.append(P("Guardrails", styles["h2"]))
    story.append(P(
        "<b>Definition:</b> checks before/after the model: allowlists, PII filters, "
        "schema validation, policy LLMs, rate limits. They exist because the model "
        "will eventually try a stupid or unsafe action.",
        styles["body"],
    ))
    story.append(P("Evaluation", styles["h2"]))
    story.append(P(
        "<b>Definition:</b> a dataset of tasks + expected behaviors (exact match, rubric, "
        "or LLM-as-judge). You cannot improve an agent by vibe-checking three demos.",
        styles["body"],
    ))
    story.append(P("Tracing / observability", styles["h2"]))
    story.append(P(
        "<b>Definition:</b> log every span: prompt, tool args, tool result, tokens, "
        "latency. When the agent “randomly” fails, traces show whether retrieval, "
        "the model, or your parser broke.",
        styles["body"],
    ))
    story.append(P("Example eval case", styles["h2"]))
    story.append(code_block("""
case = {
  "user": "Refund order 99 — I changed my mind.",
  "expect": {
    "must_call": ["search_orders"],
    "must_not_call": ["refund"],   # policy: change-of-mind not eligible
    "final_contains": "not eligible"
  }
}
# Run agent in a sandbox with fake tools, assert expect.
""".strip("\n"), styles))
    story.append(recite(
        "Ship agents with traces and a small eval set. Guardrails catch unsafe actions; "
        "evals catch silent quality regressions.",
        styles,
    ))

    # ===== 15 =====
    story.append(P("15. Production: Cost, Retries, HITL", styles["h1"]))
    story.append(make_table(
        ["Topic", "Definition / practice", "Example"],
        [
            ["Idempotency", "Same tool call twice should not double-charge.",
             "refund with idempotency key."],
            ["Retries", "Retry transient 429/5xx; do not retry fatal 400s blindly.",
             "Backoff on weather API timeout."],
            ["Caching", "Reuse embeddings / identical tool results.",
             "Same doc chunk not re-embedded."],
            ["HITL", "Human-in-the-loop: pause for approval.",
             "Show email draft; send only on click."],
            ["Sandbox", "Tools see fake data in tests.",
             "Mock GitHub in CI."],
            ["Least privilege", "Each tool gets min credentials.",
             "Read-only GitHub token for research agent."],
        ],
        styles,
        col_widths=[1.2 * inch, 2.7 * inch, 2.35 * inch],
    ))
    story.append(intuition(
        "An agent is a distributed system that can spend money. Design it like you’d "
        "design a payment API: timeouts, idempotency, audit logs, and a kill switch.",
        styles,
    ))

    # ===== 16 =====
    story.append(P("16. Mini End-to-End Example", styles["h1"]))
    story.append(P(
        "<b>Product:</b> “Research a GitHub repo and write 5 interview questions.”",
        styles["body"],
    ))
    story.append(diagram_block("""
1. User goal
2. Agent may call: fetch_readme(repo), search_docs(query), list_issues()
3. Scratchpad fills with observations
4. Structured output: { "questions": [ ... 5 items ... ] }
5. Guardrail: reject if questions mention unpublished secrets from issues
6. HITL: you approve before saving to Interview-Prep notes
""".strip("\n"), styles))
    story.append(code_block("""
SYSTEM = '''You research GitHub repos for interview prep.
Tools: fetch_readme, list_open_issues.
Do not invent APIs not in the README.
Return JSON: {"questions":[{"q": str, "why": str}]} with exactly 5 items.
Max 6 tool calls.'''

# Loop (sketch)
while steps < 6:
    msg = llm(messages, tools)
    if msg.final_json:
        validate_schema(msg.final_json)
        break
    for call in msg.tool_calls:
        messages.append(run_tool(call))  # host executes
    steps += 1
""".strip("\n"), styles))
    story.append(P(
        "This single example uses: system contract, tools, loop + max steps, structured "
        "output, a policy guardrail, and human approval — the whole course in one task.",
        styles["body"],
    ))

    # ===== 17 =====
    story.append(P("17. Recite Bank", styles["h1"]))
    bullets = [
        "Agent = LLM + tools + loop + stop conditions, hosted by your code.",
        "Chatbot answers; workflow follows a fixed graph; agent chooses the next action.",
        "Tool calling: model emits name+JSON; you execute; you return observation.",
        "ReAct: Thought → Action → Observation → … → Final.",
        "Memory is not magic — it is data you store and re-inject.",
        "RAG: retrieve chunks, then generate; agents often retrieve via a tool.",
        "Structured output makes the next program step reliable.",
        "Multi-agent = multiple prompts/roles; start with one agent.",
        "MCP standardizes how hosts discover and call tools.",
        "Evals + traces beat demo-driven development. Cap steps and spend.",
    ]
    for b in bullets:
        story.append(P("• " + b, styles["body"]))

    # ===== 18 =====
    story.append(P("18. Topic checklist (remember list)", styles["h1"]))
    story.append(P(
        "These are the topics saved for this YouTube track. New videos get added here "
        "and expanded in the PDF.",
        styles["body"],
    ))
    story.append(make_table(
        ["#", "Topic", "You have the definition if you can..."],
        [
            ["1", "Agent vs chatbot vs workflow", "Draw the three diagrams."],
            ["2", "LLM primitives", "Explain tokens, window, temperature."],
            ["3", "Agent prompting", "Write a tool+policy system prompt."],
            ["4", "Tool / function calling", "Describe who executes the function."],
            ["5", "Agent loop", "List stop conditions."],
            ["6", "ReAct", "Write a 3-step Thought/Action/Observation."],
            ["7", "Planning / replan", "Give a competitor-brief plan."],
            ["8", "Memory types", "Contrast scratchpad vs long-term DB."],
            ["9", "RAG", "Explain chunk → embed → retrieve → generate."],
            ["10", "Structured output", "Give a JSON schema example."],
            ["11", "Multi-agent patterns", "Name router vs supervisor."],
            ["12", "Frameworks map", "Say LangGraph is a state graph."],
            ["13", "MCP", "Say host vs server vs tools."],
            ["14", "Guardrails / eval / traces", "Write one eval assertion."],
            ["15", "Production", "Name idempotency and HITL."],
        ],
        styles,
        col_widths=[0.45 * inch, 2.2 * inch, 3.6 * inch],
    ))
    story.append(Spacer(1, 0.15 * inch))
    story.append(P(
        "Next: paste timestamps or notes from specific YouTube videos (LangGraph, "
        "CrewAI, OpenAI tools, etc.). Those details get merged into this sheet.",
        styles["cover_body"],
    ))

    doc.build(
        story,
        onFirstPage=make_header_footer("Building AI Agents", "Interview Prep 2026"),
        onLaterPages=make_header_footer("Building AI Agents", "Interview Prep 2026"),
    )
    print(f"Wrote {out}")


if __name__ == "__main__":
    build()
