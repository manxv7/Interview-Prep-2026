#!/usr/bin/env python3
"""Generate revision notes PDF for topics learned after memory-management notes."""

from pathlib import Path

from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Preformatted,
    HRFlowable,
)

PAGE_W, PAGE_H = A4
MARGIN = 0.7 * inch

NAVY = HexColor("#0F2744")
TEAL = HexColor("#1F6F8B")
ACCENT = HexColor("#E8F1F5")
CODE_BG = HexColor("#F4F7FA")
ROW_ALT = HexColor("#F7FAFC")
BORDER = HexColor("#D0D7DE")
MUTED = HexColor("#4A5568")
SOFT_RED = HexColor("#9B2C2C")


def make_styles():
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "cover_title", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=26, leading=32, textColor=NAVY, alignment=TA_CENTER, spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=15, textColor=TEAL, alignment=TA_CENTER, spaceAfter=6,
        ),
        "cover_body": ParagraphStyle(
            "cover_body", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, leading=14, textColor=MUTED, alignment=TA_CENTER, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=14, leading=18, textColor=NAVY, spaceBefore=12, spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=11.5, leading=15, textColor=TEAL, spaceBefore=9, spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=13, textColor=black, alignment=TA_JUSTIFY, spaceAfter=5,
        ),
        "intuition": ParagraphStyle(
            "intuition", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.5, leading=13, textColor=SOFT_RED, backColor=HexColor("#FFF7F7"),
            borderPadding=6, spaceBefore=4, spaceAfter=8,
        ),
        "recite": ParagraphStyle(
            "recite", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.5, leading=13, textColor=NAVY, backColor=ACCENT,
            borderPadding=6, spaceBefore=4, spaceAfter=8,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Code"], fontName="Courier",
            fontSize=7.6, leading=9.8, textColor=HexColor("#1A202C"), backColor=CODE_BG,
            leftIndent=4, rightIndent=4, spaceBefore=3, spaceAfter=6,
        ),
        "diagram": ParagraphStyle(
            "diagram", parent=base["Code"], fontName="Courier",
            fontSize=7.2, leading=9.3, textColor=NAVY, backColor=ACCENT,
            leftIndent=4, rightIndent=4, spaceBefore=3, spaceAfter=6,
        ),
        "toc": ParagraphStyle(
            "toc", parent=base["Normal"], fontName="Helvetica",
            fontSize=10.5, leading=16, textColor=NAVY, leftIndent=8, spaceAfter=2,
        ),
        "table_cell": ParagraphStyle(
            "table_cell", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.1, leading=11, textColor=black,
        ),
        "table_header": ParagraphStyle(
            "table_header", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.3, leading=11, textColor=white,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9, leading=12, textColor=TEAL, spaceBefore=6, spaceAfter=3,
        ),
    }


def P(text, style):
    return Paragraph(text, style)


def code_block(text, styles):
    return Preformatted(text.rstrip() + "\n", styles["code"])


def diagram_block(text, styles):
    return Preformatted(text.rstrip() + "\n", styles["diagram"])


def intuition(text, styles):
    return P(f"<b>Intuition:</b> {text}", styles["intuition"])


def recite(text, styles):
    return P(f"<b>Recite:</b> {text}", styles["recite"])


def make_table(headers, rows, styles, col_widths=None):
    data = [[Paragraph(h, styles["table_header"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), styles["table_cell"]) for c in row])
    table = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    table.setStyle(TableStyle(cmds))
    return table


def add_header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, PAGE_H - 0.45 * inch, PAGE_W - MARGIN, PAGE_H - 0.45 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, PAGE_H - 0.38 * inch, "Threads + Spring Beans Revision Notes")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.38 * inch, f"Page {doc.page}")
    canvas.line(MARGIN, 0.45 * inch, PAGE_W - MARGIN, 0.45 * inch)
    canvas.drawCentredString(
        PAGE_W / 2, 0.30 * inch,
        "SDE Interview Prep  |  volatile  |  Reentrant  |  Spring Beans",
    )
    canvas.restoreState()


def build():
    styles = make_styles()
    out = Path("/workspace/notes/Java_Threads_Volatile_Reentrant_Spring_Beans_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=0.65 * inch, bottomMargin=0.65 * inch,
        title="Java Threads, volatile, Reentrant & Spring Beans Revision Notes",
        author="Interview Prep 2026",
    )

    story = []

    # COVER
    story.append(Spacer(1, 1.1 * inch))
    story.append(P("THREADS + SPRING<br/>REVISION NOTES", styles["cover_title"]))
    story.append(Spacer(1, 0.12 * inch))
    story.append(HRFlowable(width="80%", thickness=2, color=TEAL, spaceBefore=4, spaceAfter=10, hAlign="CENTER"))
    story.append(P("Topics learned after Memory Management notes", styles["cover_sub"]))
    story.append(P("volatile | Reentrancy | Happens-Before | ThreadLocal | Spring Bean Scopes &amp; Lifecycle", styles["cover_sub"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(P(
        "Detailed revision notes with intuitions, diagrams, code snapshots, interview traps, "
        "and recite paragraphs — matching the learning style used in this prep series.",
        styles["cover_body"],
    ))
    story.append(PageBreak())

    # TOC
    story.append(P("Table of Contents", styles["h1"]))
    for item in [
        "PART A — Multithreading / Memory Visibility",
        "1. volatile — Visibility &amp; Ordering Guarantees",
        "2. Reentrant Locks — synchronized &amp; ReentrantLock",
        "3. Happens-Before, Atomicity vs Visibility",
        "4. ThreadLocal, Immutability, Deadlock (interview extras)",
        "PART B — Spring",
        "5. What is a Spring Bean?",
        "6. Bean Scopes / Types with Examples",
        "7. Bean Lifecycle in Detail",
        "8. Stereotype Annotations vs Scopes",
        "9. Quick Cheat Sheet &amp; Recite Bank",
    ]:
        story.append(P(item, styles["toc"]))
    story.append(PageBreak())

    # ===================== 1 VOLATILE =====================
    story.append(P("1. The volatile Keyword — Visibility &amp; Ordering Guarantees", styles["h1"]))
    story.append(P(
        "This ties directly into “heap is shared, so it needs synchronization.” "
        "<font face='Courier'>volatile</font> is one of Java’s two core tools for thread safety "
        "(the other being <font face='Courier'>synchronized</font>/locks).",
        styles["body"],
    ))

    story.append(P("1.1 The Problem volatile Solves: CPU Caching", styles["h2"]))
    story.append(P(
        "Modern CPUs don’t read/write main memory every time — each core has its own cache. "
        "That creates a <b>visibility problem</b> across threads.",
        styles["body"],
    ))
    story.append(code_block(
        """
public class VisibilityProblem {
    private boolean running = true; // NOT volatile

    void stopMethod() {
        running = false; // Thread A writes this
    }

    void doWork() {
        while (running) {  // Thread B reads this — might loop FOREVER
            // busy work
        }
    }
}
""".strip("\n"), styles))
    story.append(diagram_block(
        """
   Thread A (core 1)              Thread B (core 2)
   ┌─────────────┐               ┌─────────────┐
   │ Core Cache  │               │ Core Cache  │
   │ running=false│ <- written   │ running=true│ <- stale, never refreshed!
   └──────┬──────┘               └──────┬──────┘
          │                              │
          ▼                              ▼
   ┌────────────────────────────────────────┐
   │           Main Memory (Heap)           │
   │              running = false           │
   └────────────────────────────────────────┘
""".strip("\n"), styles))
    story.append(P(
        "Thread B may never see Thread A’s update because it keeps reading its own cached copy. "
        "This isn’t necessarily a logic bug — it can be a legal JVM/CPU optimization under the "
        "<b>Java Memory Model (JMM)</b>.",
        styles["body"],
    ))

    story.append(P("1.2 The Fix", styles["h2"]))
    story.append(code_block(
        """
public class VisibilityFixed {
    private volatile boolean running = true;

    void stopMethod() {
        running = false; // published to other threads
    }

    void doWork() {
        while (running) { // sees latest value
            // busy work
        }
    }
}
""".strip("\n"), styles))
    story.append(intuition(
        "volatile tells the JVM: don’t let threads keep a forever-stale view of this variable. "
        "Every read/write participates in the memory visibility rules — like removing the unreliable "
        "middleman cache for this one field.",
        styles,
    ))

    story.append(P("1.3 What volatile Actually Guarantees", styles["h2"]))
    story.append(make_table(
        ["Guarantee", "Meaning"],
        [
            ["Visibility", "A write by one thread becomes visible to other threads (no forever-stale reads)."],
            ["Ordering (happens-before)", "Prevents reordering around the volatile access; establishes happens-before."],
        ],
        styles, col_widths=[1.8 * inch, 4.5 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(code_block(
        """
class Example {
    int a = 1;
    volatile boolean flag = false;
    int b = 2;

    void writer() {
        a = 10;        // (1)
        b = 20;        // (2)
        flag = true;   // (3) volatile write — memory barrier / publish point
    }

    void reader() {
        if (flag) {    // volatile read
            // guaranteed to see a=10 AND b=20,
            // even though a and b are not volatile themselves
            System.out.println(a + " " + b);
        }
    }
}
""".strip("\n"), styles))
    story.append(P(
        "<b>Interview gold:</b> a volatile write “publishes” writes before it; a later volatile read "
        "“sees” that published state — the happens-before relationship. This is why DCL needs volatile.",
        styles["body"],
    ))

    story.append(P("1.4 What volatile Does NOT Do (#1 trap)", styles["h2"]))
    story.append(code_block(
        """
class Counter {
    volatile int count = 0;
    void increment() {
        count++;  // NOT ATOMIC, even though volatile
    }
}

// count++ is 3 steps: read -> add 1 -> write
// Thread A reads 5
// Thread B reads 5
// Thread A writes 6
// Thread B writes 6   <- one increment LOST
""".strip("\n"), styles))
    story.append(P(
        "volatile guarantees <b>visibility</b>, not <b>atomicity</b> of compound actions. Use:",
        styles["body"],
    ))
    story.append(code_block(
        """
// Option 1
synchronized void increment() { count++; }

// Option 2 (preferred for simple counters; CAS / lock-free)
AtomicInteger count = new AtomicInteger(0);
void increment() { count.incrementAndGet(); }
""".strip("\n"), styles))

    story.append(P("1.5 volatile vs synchronized", styles["h2"]))
    story.append(make_table(
        ["", "volatile", "synchronized"],
        [
            ["Visibility", "Yes", "Yes"],
            ["Atomicity", "No (single read/write only)", "Yes for the critical section"],
            ["Blocks threads?", "No", "Yes — acquires monitor"],
            ["Performance", "Cheap (no lock)", "Heavier under contention"],
            ["Use case", "Flags / single-variable state", "Compound ops / multi-field invariants"],
        ],
        styles, col_widths=[1.3 * inch, 2.4 * inch, 2.6 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(intuition(
        "volatile = lightweight “always fresh” for one variable. synchronized = full lock so only one "
        "thread runs a block — heavier, but correct for multi-step updates.",
        styles,
    ))

    story.append(PageBreak())
    story.append(P("1.6 Classic Use Case: Double-Checked Locking Singleton", styles["h2"]))
    story.append(code_block(
        """
class Singleton {
    private static volatile Singleton instance; // MUST be volatile

    public static Singleton getInstance() {
        if (instance == null) {                 // 1st check (fast path, no lock)
            synchronized (Singleton.class) {
                if (instance == null) {         // 2nd check (inside lock)
                    instance = new Singleton(); // not a single atomic machine step
                }
            }
        }
        return instance;
    }
}
""".strip("\n"), styles))
    story.append(P(
        "<b>Why volatile is mandatory:</b> <font face='Courier'>new Singleton()</font> is roughly "
        "(1) allocate memory, (2) run constructor, (3) assign reference. Without volatile, (2) and (3) "
        "can be reordered so another thread sees a non-null but only partially constructed object.",
        styles["body"],
    ))
    story.append(recite(
        "volatile guarantees visibility — threads see the latest value under JMM rules — and establishes "
        "happens-before, preventing dangerous reordering around it (critical for DCL). It does not make "
        "compound ops like count++ atomic; for those use synchronized or AtomicInteger. Rule of thumb: "
        "volatile for simple flags/single-variable state; locks/atomics when multiple steps must happen together.",
        styles,
    ))

    # ===================== 2 REENTRANT =====================
    story.append(P("2. Reentrant Locks — Why the Same Thread Can Enter Twice", styles["h1"]))
    story.append(P(
        "Without reentrancy, normal nested synchronized calls would <b>self-deadlock</b>.",
        styles["body"],
    ))

    story.append(P("2.1 The Problem: Nested Lock Needs", styles["h2"]))
    story.append(code_block(
        """
class Service {
    public synchronized void transfer() {
        validate();   // also synchronized on this
        debit();
        credit();
    }
    public synchronized void validate() { /* checks */ }
    public synchronized void debit() {}
    public synchronized void credit() {}
}
""".strip("\n"), styles))
    story.append(diagram_block(
        """
If locks were NOT reentrant:

Thread-1 calls transfer()
  → acquires lock(this)
  → calls validate()
      → wants lock(this) AGAIN
      → waits for lock to free
      → but owner is itself
      → FOREVER WAIT = self-deadlock
""".strip("\n"), styles))

    story.append(P("2.2 The Fix: Reentrant = Re-enterable by Owner", styles["h2"]))
    story.append(P(
        "If a thread already owns the lock, it may acquire it again. The lock increments a "
        "<b>hold count</b> and fully releases only when count returns to 0.",
        styles["body"],
    ))
    story.append(diagram_block(
        """
enter transfer()    holdCount = 1
  enter validate()  holdCount = 2
  exit  validate()  holdCount = 1
exit  transfer()    holdCount = 0  → other threads may enter
""".strip("\n"), styles))
    story.append(intuition(
        "The lock has an owner name tag: “Same thread that already owns me? Yes → bump counter and enter. "
        "Different thread? Wait.”",
        styles,
    ))

    story.append(P("2.3 synchronized is already reentrant", styles["h2"]))
    story.append(code_block(
        """
public class ReentrantSyncDemo {
    public synchronized void outer() {
        System.out.println("outer");
        inner(); // same thread, same lock — OK
    }
    public synchronized void inner() {
        System.out.println("inner");
    }
}

// Inheritance case also needs reentrancy:
class Child extends Parent {
    @Override public synchronized void doWork() {
        System.out.println("child");
        super.doWork(); // nested sync on same instance
    }
}
""".strip("\n"), styles))

    story.append(P("2.4 Explicit version: ReentrantLock", styles["h2"]))
    story.append(code_block(
        """
class Counter {
    private int count = 0;
    private final ReentrantLock lock = new ReentrantLock();

    void increment() {
        lock.lock();                 // holdCount 0 → 1
        try {
            count++;
            log();                   // re-enters same lock
        } finally {
            lock.unlock();           // always unlock in finally
        }
    }

    void log() {
        lock.lock();                 // holdCount 1 → 2
        try { System.out.println(count); }
        finally { lock.unlock(); }   // holdCount 2 → 1
    }
}
""".strip("\n"), styles))
    story.append(P(
        "<b>Trap:</b> every <font face='Courier'>lock()</font> needs a matching "
        "<font face='Courier'>unlock()</font>. Hold count stuck &gt; 0 means other threads starve.",
        styles["body"],
    ))

    story.append(P("2.5 What reentrancy does NOT mean", styles["h2"]))
    story.append(make_table(
        ["Myth", "Reality"],
        [
            ["Reentrant = no races", "Still need correct locking around shared data"],
            ["Reentrant = many threads inside", "Only the owning thread may re-enter"],
            ["ReentrantLock always better", "Use when you need try/timeout/fairness/conditions"],
            ["Forgot unlock is fine", "Unlike synchronized, manual unlock is required"],
        ],
        styles, col_widths=[2.2 * inch, 4.1 * inch],
    ))

    story.append(Spacer(1, 6))
    story.append(P("2.6 synchronized vs ReentrantLock", styles["h2"]))
    story.append(make_table(
        ["", "synchronized", "ReentrantLock"],
        [
            ["Reentrant?", "Yes", "Yes"],
            ["Unlock", "Automatic", "You must unlock()"],
            ["tryLock / timeout", "No", "Yes"],
            ["Fairness option", "No", "new ReentrantLock(true)"],
            ["Multiple conditions", "One wait-set", "Multiple Condition objects"],
            ["Best for", "Simple critical sections", "Advanced lock control"],
        ],
        styles, col_widths=[1.5 * inch, 2.3 * inch, 2.5 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(code_block(
        """
if (lock.tryLock()) {
    try { /* critical section */ }
    finally { lock.unlock(); }
} else {
    // lock busy — do alternate work / avoid deadlock wait
}
""".strip("\n"), styles))
    story.append(recite(
        "A lock is reentrant if the owning thread can acquire it again without blocking; a hold count "
        "tracks nested acquires and the lock releases only at zero. Java synchronized is reentrant, "
        "so nested synchronized calls / super.doWork() don’t self-deadlock. ReentrantLock adds tryLock, "
        "timeouts, fairness, and Conditions, but requires unlock in finally. Reentrancy is not shared access.",
        styles,
    ))

    # ===================== 3 HAPPENS BEFORE =====================
    story.append(PageBreak())
    story.append(P("3. Happens-Before, Atomicity vs Visibility", styles["h1"]))
    story.append(P(
        "A <b>happens-before</b> edge means writes before action A are visible to action B.",
        styles["body"],
    ))
    story.append(make_table(
        ["Rule", "Example"],
        [
            ["Unlock → later lock (same monitor)", "synchronized release publishes to next acquirer"],
            ["volatile write → later volatile read", "flag publish pattern"],
            ["Thread start → run()", "main starts worker"],
            ["Thread end → join() returns", "worker results visible after join"],
            ["Program order in one thread", "earlier statements before later ones in that thread"],
        ],
        styles, col_widths=[2.6 * inch, 3.7 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(P("Atomicity vs Visibility", styles["caption"]))
    story.append(code_block(
        """
volatile int count = 0;
count++; // visible pieces, still racy overall

synchronized void inc() { count++; }          // exclusion + visibility
AtomicInteger c = new AtomicInteger();
c.incrementAndGet();                          // CAS atomic update
""".strip("\n"), styles))
    story.append(intuition(
        "Visibility ≠ atomicity. volatile ≠ synchronized. Seeing the latest value is not the same as "
        "updating it safely in one indivisible step.",
        styles,
    ))

    # ===================== 4 EXTRAS =====================
    story.append(P("4. ThreadLocal, Immutability, Deadlock (Interview Extras)", styles["h1"]))
    story.append(P("4.1 ThreadLocal", styles["h2"]))
    story.append(P(
        "Each thread gets its own value — no sharing, so no sync needed for that value.",
        styles["body"],
    ))
    story.append(code_block(
        """
ThreadLocal<SimpleDateFormat> df =
    ThreadLocal.withInitial(() -> new SimpleDateFormat("yyyy-MM-dd"));

String format(Date d) {
    return df.get().format(d);
}

// In thread pools — always clean up to avoid leaks:
try { return df.get().format(d); }
finally { df.remove(); }
""".strip("\n"), styles))
    story.append(P(
        "<b>Memory angle:</b> values stuck on pooled threads stay reachable → apparent heap leak.",
        styles["body"],
    ))

    story.append(P("4.2 Immutability as thread-safety", styles["h2"]))
    story.append(code_block(
        """
final class User {
    private final String name;
    private final int age;
    User(String name, int age) { this.name = name; this.age = age; }
}
// After safe publication, threads can share reads without sync
""".strip("\n"), styles))

    story.append(P("4.3 Classic deadlock", styles["h2"]))
    story.append(code_block(
        """
synchronized (a) {
    synchronized (b) { /* ... */ }
}
// other thread:
synchronized (b) {
    synchronized (a) { /* ... */ } // lock-order deadlock
}
// Fixes: global lock order, tryLock + backoff, fewer locks
""".strip("\n"), styles))

    # ===================== 5 SPRING BEAN =====================
    story.append(PageBreak())
    story.append(P("5. What is a Spring Bean?", styles["h1"]))
    story.append(P(
        "A <b>Spring Bean</b> is an object whose creation, wiring, and destruction are managed by the "
        "Spring IoC container (instead of you calling <font face='Courier'>new</font> everywhere).",
        styles["body"],
    ))
    story.append(intuition(
        "You write the class; Spring owns birth → dependency injection → init → use → destroy.",
        styles,
    ))

    # ===================== 6 SCOPES =====================
    story.append(P("6. Bean Scopes / Types with Examples", styles["h1"]))
    story.append(P(
        "In interviews, “types of beans” usually means <b>scopes</b>: how many instances, how long they live.",
        styles["body"],
    ))
    story.append(make_table(
        ["Scope", "Instances", "Lifetime", "Typical use"],
        [
            ["singleton (default)", "One per container", "Startup → shutdown", "Services, repos"],
            ["prototype", "New each request", "On demand", "Stateful helpers"],
            ["request", "One per HTTP request", "Request lifetime", "Request data"],
            ["session", "One per HTTP session", "Session lifetime", "Cart / login state"],
            ["application", "One per ServletContext", "Web app lifetime", "App-wide web state"],
            ["websocket", "One per WS session", "WS lifetime", "WS components"],
        ],
        styles, col_widths=[1.35 * inch, 1.25 * inch, 1.5 * inch, 2.2 * inch],
    ))

    story.append(Spacer(1, 6))
    story.append(P("6.1 Singleton (default)", styles["h2"]))
    story.append(code_block(
        """
@Service // @Component + singleton by default
public class UserService {
    public String hello(String name) { return "Hello, " + name; }
}

@RestController
public class UserController {
    private final UserService userService; // SAME instance everywhere
    public UserController(UserService userService) {
        this.userService = userService;
    }
}
""".strip("\n"), styles))
    story.append(diagram_block(
        """
Container
┌────────────────────┐
│ UserService  ★one  │ ← Controller A/B/C all share this object
└────────────────────┘
""".strip("\n"), styles))
    story.append(P(
        "<b>Trap:</b> singletons must be stateless or carefully thread-safe. Mutable request state on a "
        "singleton field = races under concurrent requests.",
        styles["body"],
    ))
    story.append(code_block(
        """
@Service
public class BadService {
    private String currentUser; // BAD shared mutable state
}
""".strip("\n"), styles))

    story.append(P("6.2 Prototype", styles["h2"]))
    story.append(code_block(
        """
@Component
@Scope("prototype")
public class ReportBuilder {
    private final List<String> lines = new ArrayList<>();
    public void add(String line) { lines.add(line); }
    public List<String> build() { return List.copyOf(lines); }
}

@Service
public class ReportService {
    private final ObjectFactory<ReportBuilder> builders;
    public ReportService(ObjectFactory<ReportBuilder> builders) {
        this.builders = builders;
    }
    public List<String> makeReport() {
        ReportBuilder b = builders.getObject(); // NEW instance each call
        b.add("A");
        return b.build();
    }
}
""".strip("\n"), styles))
    story.append(P(
        "<b>Trap:</b> prototype injected into a singleton via constructor/field is created "
        "<b>once</b> at singleton creation. Use <font face='Courier'>ObjectFactory</font>, "
        "<font face='Courier'>@Lookup</font>, or <font face='Courier'>getBean()</font> for a fresh instance each time.",
        styles["body"],
    ))

    story.append(P("6.3 Request / Session (web)", styles["h2"]))
    story.append(code_block(
        """
@Component
@RequestScope
public class RequestContext {
    private String requestId;
    public String getRequestId() { return requestId; }
    public void setRequestId(String id) { this.requestId = id; }
}

@Component
@SessionScope
public class ShoppingCart {
    private final List<String> items = new ArrayList<>();
    public void add(String item) { items.add(item); }
}
""".strip("\n"), styles))
    story.append(intuition(
        "request = sticky note on one HTTP request. session = notebook for one user session. "
        "singleton = one shared tool for the whole app.",
        styles,
    ))

    # ===================== 7 LIFECYCLE =====================
    story.append(PageBreak())
    story.append(P("7. Bean Lifecycle in Detail", styles["h1"]))
    story.append(diagram_block(
        """
1. Instantiate                 new Bean()
2. Populate properties         DI (ctor / @Autowired / setters)
3. Aware callbacks             BeanNameAware / ApplicationContextAware...
4. BeanPostProcessor           postProcessBeforeInitialization
5. Initialization              @PostConstruct
                               InitializingBean.afterPropertiesSet()
                               custom init-method
6. BeanPostProcessor           postProcessAfterInitialization
7. Bean READY                  application uses it
8. Destruction                 @PreDestroy
                               DisposableBean.destroy()
                               custom destroy-method
                               (on container shutdown)
""".strip("\n"), styles))
    story.append(diagram_block(
        """
new → inject deps → @PostConstruct/init → ★ in use ★ → @PreDestroy/destroy
""".strip("\n"), styles))

    story.append(P("Full example", styles["caption"]))
    story.append(code_block(
        """
@Component
public class LifecycleBean implements InitializingBean, DisposableBean {
    private final UserRepository repo;

    public LifecycleBean(UserRepository repo) {
        this.repo = repo;
        System.out.println("1) Constructor + ctor DI");
    }

    @PostConstruct
    public void postConstruct() {
        System.out.println("2) @PostConstruct");
    }

    @Override
    public void afterPropertiesSet() {
        System.out.println("3) afterPropertiesSet()");
    }

    public void doWork() {
        System.out.println("4) in use");
    }

    @PreDestroy
    public void preDestroy() {
        System.out.println("5) @PreDestroy");
    }

    @Override
    public void destroy() {
        System.out.println("6) DisposableBean.destroy()");
    }
}
""".strip("\n"), styles))
    story.append(P(
        "<b>Modern preference:</b> constructor injection + <font face='Courier'>@PostConstruct</font> / "
        "<font face='Courier'>@PreDestroy</font>. Avoid implementing Spring-specific init/destroy "
        "interfaces unless needed.",
        styles["body"],
    ))

    story.append(P("Custom init/destroy via @Bean", styles["caption"]))
    story.append(code_block(
        """
@Configuration
public class AppConfig {
    @Bean(initMethod = "start", destroyMethod = "stop")
    public ConnectionPool connectionPool() {
        return new ConnectionPool();
    }
}
""".strip("\n"), styles))

    story.append(P("BeanPostProcessor", styles["h2"]))
    story.append(P(
        "Runs around <b>every</b> bean’s init — foundation for proxies/AOP-style wrapping.",
        styles["body"],
    ))
    story.append(code_block(
        """
@Component
public class AuditBeanPostProcessor implements BeanPostProcessor {
    public Object postProcessBeforeInitialization(Object bean, String name) {
        System.out.println("before init: " + name);
        return bean;
    }
    public Object postProcessAfterInitialization(Object bean, String name) {
        System.out.println("after init: " + name);
        return bean; // may return a proxy
    }
}
""".strip("\n"), styles))
    story.append(intuition(
        "Lifecycle callbacks customize one bean. BeanPostProcessor is a conveyor-belt hook for all beans.",
        styles,
    ))

    story.append(P("Scope + lifecycle destroy behavior", styles["caption"]))
    story.append(make_table(
        ["Scope", "Created when", "Destroy callbacks"],
        [
            ["singleton", "Usually at startup", "Yes, on context close"],
            ["prototype", "Each getBean/lookup", "No automatic @PreDestroy by container"],
            ["request", "Enter request", "Yes, at request end"],
            ["session", "First use in session", "Yes, at session end"],
        ],
        styles, col_widths=[1.3 * inch, 2.2 * inch, 2.8 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(P(
        "<b>Prototype destroy trap:</b> Spring creates/injects/inits it, but you own cleanup afterward.",
        styles["body"],
    ))

    # ===================== 8 STEREOTYPES =====================
    story.append(P("8. Stereotype Annotations vs Scopes", styles["h1"]))
    story.append(P(
        "Stereotypes describe <b>role</b>; scope describes <b>lifetime/cardinality</b>. Don’t mix them up.",
        styles["body"],
    ))
    story.append(make_table(
        ["Annotation", "Role"],
        [
            ["@Component", "Generic Spring-managed bean"],
            ["@Service", "Business logic layer"],
            ["@Repository", "Persistence (+ exception translation)"],
            ["@Controller / @RestController", "Web layer"],
            ["@Configuration + @Bean", "Explicit bean factory methods"],
        ],
        styles, col_widths=[2.4 * inch, 3.9 * inch],
    ))
    story.append(Spacer(1, 6))
    story.append(P("Decision guide", styles["caption"]))
    story.append(diagram_block(
        """
Stateless shared service?         → singleton (@Service)
Fresh stateful instance?          → prototype (+ ObjectFactory if needed)
One HTTP request only?            → @RequestScope
One user session?                 → @SessionScope
Setup/cleanup resources?          → @PostConstruct / @PreDestroy
Wrap/process all beans?           → BeanPostProcessor (rare in app code)
""".strip("\n"), styles))

    story.append(recite(
        "A Spring bean is container-managed. Default scope is singleton — one shared instance — so keep it "
        "stateless/thread-safe. Prototype creates a new instance per lookup; request/session are web scopes. "
        "Lifecycle: instantiate → inject → init (@PostConstruct) → use → destroy (@PreDestroy). "
        "Prototype isn’t fully destroy-managed. A prototype dependency inside a singleton is resolved once "
        "unless fetched lazily each time.",
        styles,
    ))

    # ===================== 9 CHEAT SHEET =====================
    story.append(PageBreak())
    story.append(P("9. Quick Cheat Sheet &amp; Recite Bank", styles["h1"]))
    story.append(make_table(
        ["Topic", "Say this"],
        [
            ["volatile", "Visibility + happens-before; not compound atomicity."],
            ["count++ + volatile", "Still racy — use AtomicInteger or synchronized."],
            ["DCL", "instance must be volatile to avoid seeing partial construction."],
            ["Reentrant", "Owner can re-acquire; hold count; release at 0."],
            ["synchronized", "Reentrant monitor; auto unlock; simple mutex."],
            ["ReentrantLock", "tryLock/timeout/fairness/Conditions; unlock in finally."],
            ["Happens-before", "Formal JMM visibility edges (unlock/lock, volatile, join...)."],
            ["ThreadLocal", "Per-thread copy; remove() in pools to avoid leaks."],
            ["Singleton bean", "One shared instance; must be thread-safe/stateless."],
            ["Prototype bean", "New each lookup; no auto destroy; careful with singleton DI."],
            ["Lifecycle", "new → DI → @PostConstruct → use → @PreDestroy."],
        ],
        styles, col_widths=[1.4 * inch, 4.9 * inch],
    ))
    story.append(Spacer(1, 8))
    story.append(P(
        "End of notes for topics learned after the Memory Management PDF. "
        "Practice by explaining volatile publish, reentrant hold counts, and singleton vs prototype out loud.",
        styles["body"],
    ))

    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
