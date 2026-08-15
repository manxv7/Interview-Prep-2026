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
        "Agentic AI | Workflow vs Agent | Chaining | Routing | Parallel | Orchestrator | Evaluator",
        "Study sheet for building agents: what each idea is, why it exists, "
        "and a concrete example you can recite.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "How to use this sheet",
        "1. Agentic AI Definition",
        "2. Workflow vs Agent",
        "3. Workflow Design Patterns (overview)",
        "3a. Prompt Chaining",
        "3b. Routing",
        "3c. Parallelization",
        "3d. Orchestrator–Worker",
        "3e. Evaluator–Optimizer",
        "3f. Which pattern? Decision cheat sheet",
        "4. LLM Primitives You Must Know",
        "5. Prompting for Agents",
        "6. Tool / Function Calling",
        "7. The Agent Loop",
        "8. ReAct Pattern",
        "9. Planning and Task Decomposition",
        "10. Memory",
        "11. RAG for Agents",
        "12. Structured Output",
        "13. Multi-Agent Patterns",
        "14. Frameworks (map, do not memorize APIs)",
        "15. MCP — Model Context Protocol",
        "16. Guardrails, Evaluation, Tracing",
        "17. Production: Cost, Retries, HITL",
        "18. Mini End-to-End Example",
        "19. Recite Bank",
        "20. Topic checklist (remember list)",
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

    # ===== 1 AGENTIC AI =====
    story.append(P("1. Agentic AI Definition", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> <i>Agentic AI</i> is software that uses an LLM to <b>pursue a goal "
        "by taking actions</b> in a loop. Actions include calling tools (search, code, APIs), "
        "asking a human, writing to memory, or stopping. The model is the decision-maker; "
        "your program is the body (I/O, tools, limits).",
        styles["body"],
    ))
    story.append(P(
        "<b>Need:</b> a single prompt cannot reliably do multi-step work that depends on "
        "live data or side effects (refunds, emails, repo edits). Agentic systems exist "
        "to close the gap between “generate text” and “get a job done”.",
        styles["body"],
    ))
    story.append(P("What must be true for it to be agentic", styles["h2"]))
    story.append(P(
        "1) <b>Goal</b> — a desired outcome, not just “chat”. "
        "2) <b>Actions</b> — tools or environment steps, not only tokens. "
        "3) <b>Observation</b> — results of actions feed the next decision. "
        "4) <b>Loop</b> — repeat until done, failed, or a cap (steps / time / money). "
        "5) <b>Host controls</b> — you enforce policy; the model only proposes.",
        styles["body"],
    ))
    story.append(P(
        "<b>Agentic (adjective) vs agent (noun):</b> “agentic” describes a <i>degree of "
        "autonomy</i>. A fixed 3-step chain is slightly agentic (LLMs in the steps) but "
        "is still a <b>workflow</b>. A system that may search, then write code, then retry "
        "tests until green is more agentic. Do not call every LLM app an agent.",
        styles["body"],
    ))
    story.append(intuition(
        "Think intern + laptop. You state the goal. They click tools, read the screen, "
        "and decide the next click. You still own the intern’s permissions and when they "
        "must stop and ask you.",
        styles,
    ))
    story.append(P("Example", styles["h2"]))
    story.append(P(
        "<b>Not agentic:</b> “Summarize this paragraph” — one shot, no actions.<br/>"
        "<b>Weakly agentic / workflow:</b> always extract → always translate → always format JSON.<br/>"
        "<b>Agentic:</b> “Fix the failing CI job.” The model reads logs, opens files, edits, "
        "reruns tests, and stops when tests pass or it hits max attempts.",
        styles["body"],
    ))
    story.append(recite(
        "Agentic AI = LLM + goal + actions + observations + a loop your code hosts. "
        "Autonomy is a spectrum. Using GPT does not make a product an agent.",
        styles,
    ))

    # ===== 2 WORKFLOW VS AGENT =====
    story.append(P("2. Workflow vs Agent", styles["h1"]))
    story.append(P(
        "<b>Workflow:</b> <b>you</b> (the developer) predefine the control flow. LLMs "
        "fill in steps, classify, or transform, but the graph is known at design time: "
        "A then B then C, or A then a router you wrote that can only pick B or C.",
        styles["body"],
    ))
    story.append(P(
        "<b>Agent:</b> the LLM <b>dynamically</b> chooses which step/tool comes next "
        "from a toolbox, based on observations. You did not hard-code the full path. "
        "You only coded the loop, the tools, and the stop rules.",
        styles["body"],
    ))
    story.append(diagram_block("""
WORKFLOW (developer owns the path)          AGENT (model owns the next step)
user --> [step1] --> [step2] --> out        user goal
            |                                   |
         maybe a router                      while not done:
         (still YOUR if/else)                  LLM: think + pick tool OR stop
                                               host runs tool, feeds result
                                               (max_steps / HITL / budget)

CHATBOT (for contrast): user --> one LLM call --> text  (no tools required)
""".strip("\n"), styles))
    story.append(make_table(
        ["", "Workflow", "Agent"],
        [
            ["Who picks the next step?", "Your graph / code.", "The LLM (from allowed tools)."],
            ["Path known in advance?", "Yes (or a small enum of paths).", "No — depends on observations."],
            ["Best for", "Repeatable, auditable tasks.", "Open-ended, messy tasks."],
            ["Failure mode", "Wrong graph; rigid.", "Loops, cost, surprise actions."],
            ["Debug story", "Which node broke?", "Which tool call / thought?"],
            ["Example", "Invoice: OCR → extract → validate → save.",
             "“Investigate why prod 5xx spiked.”"],
        ],
        styles,
        col_widths=[1.55 * inch, 2.35 * inch, 2.35 * inch],
    ))
    story.append(P("Same product, two designs", styles["h2"]))
    story.append(P(
        "<b>Goal:</b> “What’s the weather in Pune and should I carry an umbrella?”<br/>"
        "<b>Chatbot:</b> guesses from training data (often stale).<br/>"
        "<b>Workflow:</b> always <font face='Courier'>get_weather(city)</font> then always "
        "summarize. If city is missing, your code asks — not the model’s free choice.<br/>"
        "<b>Agent:</b> may ask for the city, or geolocate, or call weather, or refuse — "
        "it chooses from tools until it can answer.",
        styles["body"],
    ))
    story.append(intuition(
        "A workflow is a recipe card. An agent is a cook you hired: they may skip a "
        "spice or run to the store. Start with the recipe. Promote to an agent only "
        "when the recipe cannot list every branch.",
        styles,
    ))
    story.append(P(
        "<b>Practical rule (Anthropic-style):</b> prefer the <b>simplest</b> thing that "
        "works. Workflows are cheaper, faster to test, and easier to log. Agents add "
        "power and also non-determinism. Many YouTube demos are workflows wearing an "
        "“agent” label.",
        styles["body"],
    ))
    story.append(recite(
        "Workflow: you own the graph; LLMs sit in nodes. Agent: the model chooses the "
        "next action in a loop. If the path is fixed, it is a workflow even if tools exist.",
        styles,
    ))

    # ===== 3 WORKFLOW PATTERNS =====
    story.append(P("3. Workflow Design Patterns (overview)", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> reusable <b>graphs</b> for composing LLM calls when you still "
        "want developer-defined control flow. These five are the ones most YouTube / "
        "Anthropic “building effective agents” lessons teach. They are <b>workflows</b>, "
        "not fully autonomous agents — though an agent can sit inside a node.",
        styles["body"],
    ))
    story.append(make_table(
        ["Pattern", "One-line", "Need"],
        [
            ["Prompt chaining", "Output of call N is input of N+1.", "Break a hard job into easy steps."],
            ["Routing", "Classify, then send to a specialist prompt/model.", "One inbox, many kinds of tasks."],
            ["Parallelization", "Fan-out independent calls, then merge.", "Speed, or many viewpoints."],
            ["Orchestrator–worker", "Planner splits work; workers do pieces.", "Number of subtasks unknown."],
            ["Evaluator–optimizer", "Generate, critique, revise in a loop.", "Quality bar you can check."],
        ],
        styles,
        col_widths=[1.45 * inch, 2.5 * inch, 2.3 * inch],
    ))
    story.append(intuition(
        "These patterns are LEGO for LLM apps. Master them before a free-roaming agent. "
        "Most production “agents” are two or three of these graphs glued together.",
        styles,
    ))

    # ----- 3a -----
    story.append(P("3a. Prompt Chaining", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> a <b>sequence</b> of LLM (or tool) calls where each step’s "
        "output is the next step’s input. Control flow is a straight line (sometimes "
        "with a gate: “if extraction failed, stop”).",
        styles["body"],
    ))
    story.append(diagram_block("""
user input --> [LLM 1: extract] --> [gate: valid?] --no--> error to user
                                        |
                                       yes
                                        v
                               [LLM 2: transform] --> [LLM 3: format] --> output
""".strip("\n"), styles))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "One giant prompt tries to extract, reason, and format at once and gets sloppy. "
        "Chaining makes each prompt have <b>one job</b>, so you can test and cache steps.",
        styles["body"],
    ))
    story.append(P("Example — interview note pipeline", styles["h2"]))
    story.append(code_block("""
# Step 1 — extract only
raw = "User said: explain volatile in Java with happens-before..."
facts = llm("Extract bullet facts. No prose.", raw)
# -> ["volatile = visibility, not atomicity", "needs happens-before"]

# Gate
assert facts, "extraction empty — stop chain"

# Step 2 — explain
draft = llm("Write intuition + example from these facts only:", facts)

# Step 3 — format for PDF
html = llm("Turn draft into short recitable paragraphs.", draft)
""".strip("\n"), styles))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Error compounds: garbage from step 1 poisons step 3. Put <b>gates</b> "
        "(schema check, “did we get a city name?”).<br/>"
        "• Too many hops = latency and cost. Chain only where quality actually drops without it.<br/>"
        "• Passing huge transcripts between steps blows the context window — pass structured JSON.",
        styles["body"],
    ))
    story.append(recite(
        "Prompt chaining = pipeline. Each LLM call does one job; output feeds the next. "
        "Add a validation gate between steps so bad extractions never reach the writer.",
        styles,
    ))

    # ----- 3b -----
    story.append(P("3b. Routing", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> a first LLM (or classifier) <b>labels</b> the request, then "
        "your code sends it to a <b>specialist</b> prompt, model, or tool set. The router "
        "does not do the whole job; it only chooses the door.",
        styles["body"],
    ))
    story.append(diagram_block("""
                    +-- billing_prompt + billing_tools
user --> [router] --+-- tech_prompt    + logs_tools
                    +-- general_prompt (fallback)
                    +-- "ask clarifying question" (if label = unknown)
""".strip("\n"), styles))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "One mega-prompt with every tool hallucinates the wrong tool. Routing keeps "
        "each specialist small (fewer tools, tighter policy).",
        styles["body"],
    ))
    story.append(P("Example", styles["h2"]))
    story.append(code_block("""
ROUTE_SCHEMA = {"type": "object", "properties": {
  "bucket": {"enum": ["dsa", "java", "spring", "agents", "unknown"]},
  "reason": {"type": "string"}
}, "required": ["bucket", "reason"]}

route = llm_json("Classify study question.", user, schema=ROUTE_SCHEMA)
if route["bucket"] == "unknown":
    return "Is this DSA, Java, Spring, or AI agents?"
specialists = {
  "dsa": dsa_tutor, "java": java_tutor,
  "spring": spring_tutor, "agents": agents_tutor,
}
answer = specialists[route["bucket"]](user)
""".strip("\n"), styles))
    story.append(intuition(
        "A hospital triage nurse is a router. They do not perform surgery; they send "
        "you to the right ward. Wrong triage is worse than a slightly slower specialist.",
        styles,
    ))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Always include <b>unknown / other</b> plus a clarifying question — do not force a bucket.<br/>"
        "• Router should output structured JSON, not prose (“I think this is Java-ish”).<br/>"
        "• Overlapping labels (Java + Spring) need a priority rule or multi-label + merge.",
        styles["body"],
    ))
    story.append(recite(
        "Routing = classify then dispatch. The router picks a specialist prompt/toolset. "
        "It is still a workflow: the set of doors is fixed by you.",
        styles,
    ))

    # ----- 3c -----
    story.append(P("3c. Parallelization", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> run <b>independent</b> LLM or tool calls at the same time, "
        "then <b>aggregate</b>. Two flavors: <b>sectioning</b> (split a task into parts) "
        "and <b>voting</b> (same task, many samples, take majority or a judge).",
        styles["body"],
    ))
    story.append(diagram_block("""
SECTIONING                         VOTING
task --> worker A \\                prompt --> sample1 \\
     --> worker B  --> merge            --> sample2  --> vote / judge --> answer
     --> worker C /                     --> sample3 /
""".strip("\n"), styles))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "Serial chaining waits for each hop. If subtasks do not depend on each other "
        "(summarize 10 URLs), parallel cuts wall-clock time. Voting reduces one-shot "
        "flukes for classification or fragile extraction.",
        styles["body"],
    ))
    story.append(P("Example — sectioning", styles["h2"]))
    story.append(code_block("""
pages = ["pr_diff.md", "ci_log.txt", "readme.md"]  # independent
# run llm.summarize(p) concurrently for each page
partials = parallel_map(summarize, pages)
brief = llm("Merge these summaries into 8 bullets. Deduplicate.", partials)
""".strip("\n"), styles))
    story.append(P("Example — voting", styles["h2"]))
    story.append(code_block("""
prompt = "Is this code review comment a blocker? yes/no only:\\n" + comment
votes = [llm(prompt, temperature=0.7) for _ in range(5)]  # or true parallel
answer = majority(votes)  # e.g. yes,yes,no,yes,yes -> yes
""".strip("\n"), styles))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Only parallelize <b>independent</b> work. If B needs A’s output, that is chaining.<br/>"
        "• Fan-out multiplies cost. 5 votes = 5× tokens.<br/>"
        "• Merge step must handle disagreements and duplicates, not concatenate blindly.<br/>"
        "• Rate limits: burst of calls can 429 — use a semaphore.",
        styles["body"],
    ))
    story.append(recite(
        "Parallelization = fan-out then merge. Sectioning splits independent parts; "
        "voting repeats the same question to reduce flukes. Never parallelize true dependencies.",
        styles,
    ))

    # ----- 3d -----
    story.append(P("3d. Orchestrator–Worker", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> a lead LLM (<b>orchestrator</b>) <b>plans</b> subtasks whose "
        "<b>count and shape are not known in advance</b>, dispatches each to a "
        "<b>worker</b> (LLM and/or tools), then synthesizes. This is the workflow closest "
        "to an agent: the planner is dynamic, but workers usually have a narrow job.",
        styles["body"],
    ))
    story.append(diagram_block("""
user goal --> [orchestrator: write subtasks JSON]
                    |
        +-----------+-----------+
        v           v           v
     worker1     worker2     worker3   (often in parallel)
        |           |           |
        +-----------+-----------+
                    v
            [orchestrator: combine / maybe spawn more]
                    v
                 final answer
""".strip("\n"), styles))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "Chaining assumes you already know “there are exactly 3 steps.” Research, "
        "codebase Q&amp;A, and “cover these N unknown files” need a planner that "
        "<b>emits a variable-length task list</b>.",
        styles["body"],
    ))
    story.append(P("Example — “Make revision notes from these files”", styles["h2"]))
    story.append(code_block("""
plan = orchestrator(
    'List subtasks. JSON: {"tasks":[{"id":"t1","file":"...","ask":"extract"}]}'
)
# plan.tasks might be 2 items today and 7 tomorrow — unknown at design time

results = []
for t in plan["tasks"]:
    results.append(worker(t["ask"], read(t["file"])))  # or parallel

final = orchestrator("Merge worker outputs. Deduplicate. Recite bank at end.", results)
""".strip("\n"), styles))
    story.append(intuition(
        "A film director (orchestrator) does not shoot every scene. They hand scene "
        "lists to camera teams (workers), then cut the movie. If a scene fails, the "
        "director can add a reshoot — that is a second orchestrator turn.",
        styles,
    ))
    story.append(P("Vs routing vs agent", styles["h2"]))
    story.append(P(
        "<b>Routing:</b> one label, one specialist, usually one hop.<br/>"
        "<b>Orchestrator–worker:</b> many subtasks, invented at runtime, then merge.<br/>"
        "<b>Full agent:</b> workers might themselves loop with tools; no fixed "
        "“plan then execute then merge” skeleton unless you coded it.",
        styles["body"],
    ))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Orchestrator emits 40 tiny tasks → cost explosion. Cap <font face='Courier'>len(tasks)</font>.<br/>"
        "• Vague tasks (“look at the code”) make workers ramble — force file + question.<br/>"
        "• Workers need isolated context (only their file), not the whole repo every time.",
        styles["body"],
    ))
    story.append(recite(
        "Orchestrator–worker: a planner LLM creates a dynamic task list; workers execute "
        "each piece; the orchestrator merges. Use when you cannot hard-code the number of steps.",
        styles,
    ))

    # ----- 3e -----
    story.append(P("3e. Evaluator–Optimizer", styles["h1"]))
    story.append(P(
        "<b>Definition:</b> a <b>generator</b> produces a candidate; an <b>evaluator</b> "
        "(LLM, tests, linter, rubric) scores it and returns feedback; the generator "
        "<b>revises</b>. Repeat until pass or max rounds. This is a <b>closed loop</b> "
        "you designed — the exit condition is explicit (score ≥ threshold, tests green).",
        styles["body"],
    ))
    story.append(diagram_block("""
seed / user req --> [generator] --> candidate
                         ^               |
                         |               v
                         |         [evaluator]
                         |          /        \\
                         |       fail        pass
                         |         |           |
                         +--- feedback       accept
                              (max_rounds)
""".strip("\n"), styles))
    story.append(P("Need", styles["h2"]))
    story.append(P(
        "First drafts are sloppy (weak intuition, missing edge cases, broken JSON). "
        "A second model (or unit tests) is often better at <b>finding</b> problems than "
        "the writer is at avoiding them in one shot.",
        styles["body"],
    ))
    story.append(P("Example — notes quality loop", styles["h2"]))
    story.append(code_block("""
draft = generator("Write 'volatile' notes: definition, intuition, example.")

for round in range(3):
    verdict = evaluator(
        'Rubric: definition? intuition? example? JSON: {"pass": bool, "issues": [str]}',
        draft,
    )
    if verdict["pass"]:
        break
    draft = generator("Revise. Fix ONLY these issues:\\n" + str(verdict["issues"]),
                      prior=draft)

# Even better evaluator: run pytest / JSON schema — not only an LLM judge.
""".strip("\n"), styles))
    story.append(P("Example — code (better evaluator)", styles["h2"]))
    story.append(P(
        "Generator writes a function. Evaluator is <b>not</b> another LLM: you run "
        "unit tests. If tests fail, paste stderr back to the generator. LLM-as-judge "
        "is for subjective quality (clarity); <b>grounded</b> evaluators (tests, schema, "
        "compiler) are stronger when you can write them.",
        styles["body"],
    ))
    story.append(intuition(
        "This is draft → teacher’s red pen → rewrite. The teacher must have a rubric. "
        "“Make it better” with no rubric is an infinite loop of vibes.",
        styles,
    ))
    story.append(P("Traps", styles["h2"]))
    story.append(P(
        "• Evaluator and generator sharing the same prompt/model can rubber-stamp junk — "
        "use a stricter evaluator prompt or a real checker.<br/>"
        "• No max_rounds → ping-pong forever. Cap at 2–4.<br/>"
        "• Feedback must be <b>actionable</b> (“missing happens-before example”) not “needs work”.",
        styles["body"],
    ))
    story.append(recite(
        "Evaluator–optimizer: generate, score against a rubric or tests, revise, until "
        "pass or max rounds. Prefer machine checks (schema, tests) over vibe judges when possible.",
        styles,
    ))

    # ----- 3f -----
    story.append(P("3f. Which pattern? Decision cheat sheet", styles["h1"]))
    story.append(make_table(
        ["If you notice...", "Start with"],
        [
            ["Fixed steps you can name today (extract → write → format)", "Prompt chaining + gates"],
            ["One inbox, several kinds of questions / tools", "Routing"],
            ["Independent sub-jobs or you want majority vote", "Parallelization"],
            ["You cannot know how many subtasks until runtime", "Orchestrator–worker"],
            ["Quality matters and you have a rubric or tests", "Evaluator–optimizer"],
            ["Path cannot be listed; environment is messy", "True agent loop (later sections)"],
        ],
        styles,
        col_widths=[3.5 * inch, 2.75 * inch],
    ))
    story.append(P(
        "You can <b>compose</b> them: route a ticket → orchestrate workers → evaluate "
        "the draft. Composition is still a workflow until some node is a free tool loop.",
        styles["body"],
    ))
    story.append(recite(
        "Default to chaining, then routing, then parallel. Use orchestrator when the "
        "task list is dynamic. Use evaluator when you can define “good”. Use a full "
        "agent only when those graphs are not enough.",
        styles,
    ))

    # ===== 4 =====
    story.append(P("4. LLM Primitives You Must Know", styles["h1"]))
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
    story.append(P("5. Prompting for Agents", styles["h1"]))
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
    story.append(P("6. Tool / Function Calling", styles["h1"]))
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
    story.append(P("7. The Agent Loop", styles["h1"]))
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
    story.append(P("8. ReAct Pattern", styles["h1"]))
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
    story.append(P("9. Planning and Task Decomposition", styles["h1"]))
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
    story.append(P("10. Memory", styles["h1"]))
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
    story.append(P("11. RAG for Agents", styles["h1"]))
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
    story.append(P("12. Structured Output", styles["h1"]))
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
    story.append(P("13. Multi-Agent Patterns", styles["h1"]))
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
    story.append(P("14. Frameworks (map, do not memorize APIs)", styles["h1"]))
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
    story.append(P("15. MCP — Model Context Protocol", styles["h1"]))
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
    story.append(P("16. Guardrails, Evaluation, Tracing", styles["h1"]))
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
    story.append(P("17. Production: Cost, Retries, HITL", styles["h1"]))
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
    story.append(P("18. Mini End-to-End Example", styles["h1"]))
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
    story.append(P("19. Recite Bank", styles["h1"]))
    bullets = [
        "Agentic AI = goal + actions + observations + a hosted loop. Autonomy is a spectrum.",
        "Workflow: you own the graph. Agent: the model picks the next tool/step.",
        "Prompt chaining: pipeline of single-job LLM calls with validation gates.",
        "Routing: classify then dispatch to a specialist (fixed set of doors).",
        "Parallelization: fan-out independent work (sectioning) or vote (same prompt, N samples).",
        "Orchestrator–worker: dynamic task list, workers execute, planner merges.",
        "Evaluator–optimizer: generate → rubric/tests → revise until pass or max rounds.",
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
    story.append(P("20. Topic checklist (remember list)", styles["h1"]))
    story.append(P(
        "These are the topics saved for this YouTube track. New videos get added here "
        "and expanded in the PDF.",
        styles["body"],
    ))
    story.append(make_table(
        ["#", "Topic", "You have the definition if you can..."],
        [
            ["1", "Agentic AI", "List goal, actions, observations, loop, host."],
            ["2", "Workflow vs agent", "Say who picks the next step."],
            ["3a", "Prompt chaining", "Give a 3-step extract→write→format."],
            ["3b", "Routing", "Name router vs specialist."],
            ["3c", "Parallelization", "Sectioning vs voting."],
            ["3d", "Orchestrator–worker", "Why the task count is unknown."],
            ["3e", "Evaluator–optimizer", "Name a grounded evaluator (tests)."],
            ["4", "LLM primitives", "Explain tokens, window, temperature."],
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
