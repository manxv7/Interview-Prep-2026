#!/usr/bin/env python3
"""Generate Java Memory Management revision notes PDF."""

from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white, black
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    Preformatted,
    ListFlowable,
    ListItem,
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
    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=34,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=12,
            leading=16,
            textColor=TEAL,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "cover_body": ParagraphStyle(
            "cover_body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=NAVY,
            spaceBefore=14,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=TEAL,
            spaceBefore=10,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=black,
            alignment=TA_JUSTIFY,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=black,
            leftIndent=12,
            spaceAfter=2,
        ),
        "intuition": ParagraphStyle(
            "intuition",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=9.5,
            leading=13,
            textColor=SOFT_RED,
            backColor=HexColor("#FFF7F7"),
            borderPadding=6,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "recite": ParagraphStyle(
            "recite",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=9.5,
            leading=13,
            textColor=NAVY,
            backColor=ACCENT,
            borderPadding=6,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "code": ParagraphStyle(
            "code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.8,
            leading=10,
            textColor=HexColor("#1A202C"),
            backColor=CODE_BG,
            leftIndent=4,
            rightIndent=4,
            spaceBefore=3,
            spaceAfter=6,
        ),
        "diagram": ParagraphStyle(
            "diagram",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.4,
            leading=9.5,
            textColor=NAVY,
            backColor=ACCENT,
            leftIndent=4,
            rightIndent=4,
            spaceBefore=3,
            spaceAfter=6,
        ),
        "toc": ParagraphStyle(
            "toc",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=16,
            textColor=NAVY,
            leftIndent=8,
            spaceAfter=2,
        ),
        "table_cell": ParagraphStyle(
            "table_cell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11,
            textColor=black,
        ),
        "table_header": ParagraphStyle(
            "table_header",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.4,
            leading=11,
            textColor=white,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=TEAL,
            spaceBefore=6,
            spaceAfter=3,
        ),
    }
    return styles


def P(text, style):
    return Paragraph(text.replace("\n", "<br/>"), style)


def code_block(text, styles):
    # Escape nothing special for Preformatted; keep monospace block
    return Preformatted(text.rstrip() + "\n", styles["code"])


def diagram_block(text, styles):
    return Preformatted(text.rstrip() + "\n", styles["diagram"])


def intuition(text, styles):
    return P(f"<b>Intuition:</b> {text}", styles["intuition"])


def recite(text, styles):
    return P(f"<b>Recite:</b> {text}", styles["recite"])


def make_table(headers, rows, styles, col_widths=None):
    header_row = [Paragraph(h, styles["table_header"]) for h in headers]
    data = [header_row]
    for row in rows:
        data.append([Paragraph(str(c), styles["table_cell"]) for c in row])
    table = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (0, 0), (-1, 0), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    table.setStyle(TableStyle(style_cmds))
    return table


def add_header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, PAGE_H - 0.45 * inch, PAGE_W - MARGIN, PAGE_H - 0.45 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, PAGE_H - 0.38 * inch, "Java Memory Management Revision Notes")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.38 * inch, f"Page {doc.page}")
    canvas.line(MARGIN, 0.45 * inch, PAGE_W - MARGIN, 0.45 * inch)
    canvas.drawCentredString(
        PAGE_W / 2,
        0.30 * inch,
        "SDE Interview Prep  |  Concepts  |  Intuitions  |  Code Experiments",
    )
    canvas.restoreState()


def build():
    styles = make_styles()
    out = Path("/workspace/notes/Java_Memory_Management_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="Java Memory Management Revision Notes",
        author="Interview Prep 2026",
    )

    story = []
    usable = PAGE_W - 2 * MARGIN

    # -------------------- COVER --------------------
    story.append(Spacer(1, 1.3 * inch))
    story.append(P("JAVA MEMORY<br/>MANAGEMENT", styles["cover_title"]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(HRFlowable(width="80%", thickness=2, color=TEAL, spaceBefore=4, spaceAfter=10, hAlign="CENTER"))
    story.append(P("Complete Revision Notes with Code Snapshots", styles["cover_sub"]))
    story.append(
        P(
            "JVM Runtime Areas | Stack &amp; Heap | GC Algorithms | References | OOME / SOE",
            styles["cover_sub"],
        )
    )
    story.append(Spacer(1, 0.25 * inch))
    story.append(
        P(
            "A structured revision cheat-sheet covering JVM memory layout, stack isolation, "
            "heap generations, garbage collection, reference types, String pool, and interview "
            "experiments for StackOverflowError / OutOfMemoryError.",
            styles["cover_body"],
        )
    )
    story.append(Spacer(1, 0.2 * inch))
    story.append(
        P(
            "How to use: skim concept tables for quick recall, re-read code snapshots for muscle "
            "memory, and practice the recite paragraphs before interviews.",
            styles["cover_body"],
        )
    )
    story.append(PageBreak())

    # -------------------- TOC --------------------
    story.append(P("Table of Contents", styles["h1"]))
    toc_items = [
        "1. JVM Memory Map — Big Picture",
        "2. Per-Thread Stack Isolation &amp; Thread Safety",
        "3. Anatomy of a Stack Frame",
        "4. Stack vs Heap — Contrast Table",
        "5. Configuring Stack &amp; Heap Memory",
        "6. Program Counter (PC Register)",
        "7. Method Area / Metaspace",
        "8. String Pool, == vs equals(), intern()",
        "9. Heap Structure — Young / Old / G1 Regions",
        "10. Minor GC vs Major GC vs Full GC",
        "11. Survivor Overflow, Dynamic Age, Large Objects",
        "12. Why Java GC Handles Circular References (vs C++)",
        "13. Reference Types — Strong, Soft, Weak, Phantom",
        "14. GC Algorithms — Mark &amp; Sweep, Mark Compact, Copying",
        "15. StackOverflowError &amp; OutOfMemoryError Experiments",
        "16. Quick Cheat Sheet &amp; Recite Bank",
    ]
    for item in toc_items:
        story.append(P(item, styles["toc"]))
    story.append(PageBreak())

    # -------------------- 1 --------------------
    story.append(P("1. JVM Memory Map — Big Picture", styles["h1"]))
    story.append(
        P(
            "The JVM process memory is not just “the heap.” For interviews, separate "
            "<b>per-thread</b> areas from <b>shared</b> areas.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
Thread-1                Thread-2                Thread-3
┌─────────────┐        ┌─────────────┐        ┌─────────────┐
│ PC Register │        │ PC Register │        │ PC Register │
│ JVM Stack   │        │ JVM Stack   │        │ JVM Stack   │
│  (frames)   │        │  (frames)   │        │  (frames)   │
└──────┬──────┘        └──────┬──────┘        └──────┬──────┘
       │                      │                      │
       └──────────────────────┼──────────────────────┘
                              ▼
                 ┌──────────────────────────┐
                 │     Shared HEAP          │  objects / arrays / String pool
                 ├──────────────────────────┤
                 │ Method Area / Metaspace  │  class metadata, bytecode, statics
                 └──────────────────────────┘
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        make_table(
            ["Area", "Per-thread?", "Holds", "Config / Notes"],
            [
                ["PC Register", "Yes", "Current bytecode address", "Tiny; not sized by -Xmx"],
                ["JVM Stack", "Yes", "Frames, locals, operand stack", "-Xss / Thread stackSize"],
                ["Heap", "No (shared)", "Objects &amp; arrays", "-Xms / -Xmx"],
                ["Method Area / Metaspace", "No (shared)", "Class metadata, statics, bytecode", "-XX:MaxMetaspaceSize"],
            ],
            styles,
            col_widths=[1.35 * inch, 0.95 * inch, 2.0 * inch, 2.0 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        intuition(
            "Stacks are private call histories. The heap is the shared warehouse of objects. "
            "That single design choice explains most concurrency memory questions.",
            styles,
        )
    )

    # -------------------- 2 --------------------
    story.append(P("2. Per-Thread Stack Isolation &amp; Thread Safety", styles["h1"]))
    story.append(
        P(
            "Each thread gets its <b>own private JVM stack</b>, created when the thread starts and "
            "destroyed when the thread dies. This is a fundamental HotSpot/JVM rule and a favorite "
            "interview question.",
            styles["body"],
        )
    )
    story.append(
        P(
            "<b>Why don’t local variables need synchronization?</b> Because they live on a "
            "per-thread stack that no other thread can see. The heap is shared, so objects accessed "
            "by multiple threads need synchronization (synchronized, locks, concurrent collections, etc.).",
            styles["body"],
        )
    )
    story.append(P("Demonstrating independent stacks", styles["caption"]))
    story.append(code_block(
        """
public class ThreadStackDemo {
    public static void main(String[] args) {
        Runnable task = () -> {
            String name = Thread.currentThread().getName();
            try {
                recurse(0);
            } catch (StackOverflowError e) {
                System.out.println(name + " overflowed independently!");
            }
        };
        new Thread(task, "Thread-A").start();
        new Thread(task, "Thread-B").start();
    }
    static void recurse(int depth) {
        recurse(depth + 1); // no base case -> StackOverflowError
    }
}
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        P(
            "Thread-A and Thread-B each blow their own stack independently. One overflowing does not "
            "corrupt the other thread’s frames.",
            styles["body"],
        )
    )
    story.append(P("Custom stack size / iterative escape hatch", styles["caption"]))
    story.append(code_block(
        """
// Larger stack for one thread (bytes; platform-dependent)
Thread t = new Thread(null, task, "DeepRecursion", 8 * 1024 * 1024);
t.start();

// Better interview answer for deep recursion: use a heap Deque
static void iterativeTraversal(TreeNode root) {
    Deque<TreeNode> stack = new ArrayDeque<>(); // HEAP, not thread stack
    stack.push(root);
    while (!stack.isEmpty()) {
        TreeNode node = stack.pop();
        process(node);
        if (node.right != null) stack.push(node.right);
        if (node.left != null) stack.push(node.left);
    }
}
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        make_table(
            ["Design choice", "Why"],
            [
                ["One stack per thread", "Each thread has its own sequential call history"],
                ["Stack is thread-local", "Locals are thread-safe without locks — performance win"],
                ["Heap is shared", "Objects must be passable between threads"],
                ["Fixed max stack size", "Bounds runaway recursion; configured via -Xss"],
            ],
            styles,
            col_widths=[1.8 * inch, 4.5 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        recite(
            "Every thread gets a private stack of frames. Locals are inherently thread-safe; "
            "shared heap objects are not. Deep recursion can SOE independently per thread; prefer "
            "iterative heap stacks for deep graphs.",
            styles,
        )
    )

    # -------------------- 3 --------------------
    story.append(P("3. Anatomy of a Stack Frame", styles["h1"]))
    story.append(
        P(
            "A thread stack is a LIFO structure of <b>stack frames</b>. One frame is pushed per method "
            "call and popped on return.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
public class StackDemo {
    public static void main(String[] args) {   // frame 1
        int a = 5;
        int result = square(a);                // pushes frame 2
        System.out.println(result);
    }
    static int square(int x) {                 // frame 2
        int y = multiply(x, x);                // pushes frame 3
        return y;
    }
    static int multiply(int a, int b) {        // frame 3
        return a * b;
    }
}
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
   ┌─────────────────────────┐  ← top (currently executing)
   │ Frame 3: multiply(x,x)  │     locals: a=5, b=5
   ├─────────────────────────┤
   │ Frame 2: square(5)      │     locals: x=5, y=(pending)
   ├─────────────────────────┤
   │ Frame 1: main()         │     locals: a=5, result=(pending)
   └─────────────────────────┘  ← bottom
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("What’s inside ONE stack frame (JVM spec)", styles["caption"]))
    story.append(diagram_block(
        """
┌───────────────────────────────────────┐
│              Stack Frame              │
├───────────────────────────────────────┤
│ 1. Local Variable Array               │  primitives, object refs, params
│    [0]=this, [1]=x, [2]=y ...         │
├───────────────────────────────────────┤
│ 2. Operand Stack                      │  scratchpad for expressions
│    (push 5, push 5, imul)             │
├───────────────────────────────────────┤
│ 3. Frame Data                         │  constant pool ref, return addr,
│                                       │  exception table linkage
└───────────────────────────────────────┘
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        P(
            "<b>Operand stack intuition:</b> bytecode arithmetic uses it like a tiny calculator.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
iload_1      // push a
iload_2      // push b
imul         // pop both, multiply, push result
istore_3     // pop result into local var
""".strip(
            "\n"
        ),
        styles,
    ))

    # -------------------- 4 --------------------
    story.append(P("4. Stack vs Heap — Contrast Table", styles["h1"]))
    story.append(
        make_table(
            ["", "Stack", "Heap"],
            [
                ["Instances", "One per thread", "One per JVM (shared)"],
                ["Created when", "Thread starts", "JVM starts"],
                ["Destroyed when", "Thread dies", "JVM exit / GC reclaims objects"],
                ["Visibility", "Private to owning thread", "Visible to all threads"],
                ["Needs sync?", "No (thread-local)", "Yes, for shared mutable objects"],
                ["Size control", "-Xss (or Thread ctor)", "-Xms / -Xmx"],
                ["Overflow error", "StackOverflowError", "OutOfMemoryError"],
                ["Stores", "Frames, primitives, refs", "Objects, arrays, pooled Strings"],
            ],
            styles,
            col_widths=[1.2 * inch, 2.5 * inch, 2.6 * inch],
        )
    )

    # -------------------- 5 --------------------
    story.append(PageBreak())
    story.append(P("5. Configuring Stack &amp; Heap Memory", styles["h1"]))
    story.append(
        P(
            "Neither stack nor heap has one universal fixed size. Defaults depend on JVM, OS, and machine "
            "ergonomics — interviews care that you know the <b>knobs</b> and the <b>errors</b>.",
            styles["body"],
        )
    )
    story.append(P("Heap flags", styles["h2"]))
    story.append(code_block(
        """
java -Xms512m -Xmx2g MyApp

# Inspect flags
java -XX:+PrintFlagsFinal -version | grep -E 'HeapSize|MaxHeapSize'

# At runtime
Runtime.getRuntime().maxMemory();    // roughly -Xmx
Runtime.getRuntime().totalMemory();  // currently committed
Runtime.getRuntime().freeMemory();   // free within committed
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        P(
            "Typical modern HotSpot ergonomics often choose a fraction of RAM for heap (commonly discussed "
            "as roughly ~1/64 RAM for initial and ~1/4 RAM for max — exact formula varies by version). "
            "Overflow: <b>OutOfMemoryError: Java heap space</b>.",
            styles["body"],
        )
    )
    story.append(P("Stack flags", styles["h2"]))
    story.append(code_block(
        """
java -Xss512k MyApp
java -Xss1m MyApp

// Per-thread override (bytes)
new Thread(null, task, "worker", 8 * 1024 * 1024);
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        P(
            "Default stack is often around ~1MB on many Linux/x64 HotSpot setups (can vary). "
            "N threads ≈ N × stack size of reserved virtual memory. Overflow: <b>StackOverflowError</b>.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
JVM process memory (simplified)
┌────────────────────────────────────────────┐
│ Heap (-Xmx)        ← objects, arrays, pool │
│ Metaspace          ← class metadata        │
│ Thread stacks      ← N × (-Xss)            │
│ Native / code cache / direct buffers ...   │
└────────────────────────────────────────────┘
Total RSS can exceed -Xmx because stacks + Metaspace + native are extra.
""".strip(
            "\n"
        ),
        styles,
    ))

    # -------------------- 6 --------------------
    story.append(P("6. Program Counter (PC Register)", styles["h1"]))
    story.append(
        P(
            "Each thread has its own <b>PC register</b> — a bookmark pointing at the bytecode instruction "
            "currently being executed. After each instruction, the JVM advances it.",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Point", "Detail"],
            [
                ["Per-thread?", "Yes — like the stack; threads don’t share execution position"],
                ["Java code", "PC holds address of current bytecode instruction"],
                ["Native/JNI", "PC is undefined / not meaningful for bytecode"],
                ["Configurable?", "No meaningful -X flag; tiny structure"],
            ],
            styles,
            col_widths=[1.4 * inch, 4.9 * inch],
        )
    )
    story.append(
        intuition(
            "PC = which line of bytecode this thread is on. Stack = its call history and locals. "
            "Together they define a thread’s execution state.",
            styles,
        )
    )

    # -------------------- 7 --------------------
    story.append(P("7. Method Area / Metaspace", styles["h1"]))
    story.append(
        P(
            "The <b>Method Area</b> is JVM-wide shared storage for <b>class-level data</b>. HotSpot JDK 8+ "
            "implements much of this as <b>Metaspace</b> (native memory). Pre-Java 8: <b>PermGen</b>.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Stores: class metadata, method bytecode, runtime constant pool, static variables, "
            "constructor/method metadata.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
class Counter {
    static int count = 0; // class data (Method Area / Metaspace)
    int value;            // instance field lives with object on HEAP
}
Counter a = new Counter(); // object on heap
Counter b = new Counter(); // another object on heap
// Counter.count is ONE shared static
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(code_block(
        """
# Java 8+
java -XX:MaxMetaspaceSize=256m MyApp

# Pre-Java 8 (historical interview trivia)
java -XX:MaxPermSize=256m MyApp
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        intuition(
            "Method Area = blueprint (class). Heap = houses built from the blueprint (objects). "
            "OOM: Metaspace often means classloader leaks or too many generated classes.",
            styles,
        )
    )

    # -------------------- 8 --------------------
    story.append(PageBreak())
    story.append(P("8. String Pool, == vs equals(), intern()", styles["h1"]))
    story.append(
        P(
            "The <b>String pool</b> is a deduplication cache for string literals in the heap "
            "(since Java 7+, not PermGen). Literals are reused; <b>new String(...)</b> forces a fresh object.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
String a = "hello";              // literal -> String Pool
String b = "hello";              // reuse pooled object -> a == b is true
String c = new String("hello");  // NEW heap object outside reuse path
String d = c.intern();           // pool reference -> d == a is true

a == b        // true  (same identity)
a == c        // false (different identity)
a.equals(c)   // true  (same content)
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
Reference a ──┐
               ├──► [0x1000: "hello"]   pooled object
Reference b ──┘

Reference c ──────► [0x2050: "hello"]   separate object, same text
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        make_table(
            ["Operator / Method", "Meaning"],
            [
                ["== (objects)", "Identity — same memory address / same object?"],
                [".equals()", "Logical content equality — only if class overrides it"],
                ["Object.equals default", "Same as == unless overridden"],
                ["String.intern()", "Return pooled equivalent; add literal to pool if missing"],
            ],
            styles,
            col_widths=[1.8 * inch, 4.5 * inch],
        )
    )
    story.append(code_block(
        """
Person p1 = new Person("Alice");
Person p2 = new Person("Alice");
p1 == p2        // false — two heap objects
p1.equals(p2)   // false unless Person overrides equals() by value
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        recite(
            "== compares references (identity). equals compares content only if overridden. "
            "new String(\"hello\") == \"hello\" is false because new allocates a distinct object.",
            styles,
        )
    )

    # -------------------- 9 --------------------
    story.append(P("9. Heap Structure — Young / Old / G1 Regions", styles["h1"]))
    story.append(
        P(
            "The heap holds all Java objects and arrays and is shared by all threads. HotSpot is "
            "<b>generational</b>: most objects die young, so GC focuses cheaply on the nursery first.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
┌─────────────────────────────────────────────────────────┐
│                         HEAP                            │
│  Young Generation                 Old Generation        │
│ ┌─────────────────────┐          ┌──────────────────┐   │
│ │ Eden                │          │                  │   │
│ │ Survivor S0         │ ───────► │ Tenured / Old    │   │
│ │ Survivor S1         │          │                  │   │
│ └─────────────────────┘          └──────────────────┘   │
└─────────────────────────────────────────────────────────┘
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Young Generation", styles["h2"]))
    story.append(
        P(
            "<b>Eden:</b> almost every <font face='Courier'>new</font> lands here first (often via a "
            "per-thread TLAB — Thread Local Allocation Buffer — to avoid allocation contention).<br/>"
            "<b>Survivor S0/S1:</b> two spaces; only one is the destination (“to”) space at a time. "
            "After Minor GC, live objects from Eden + from-survivor are copied into to-survivor; roles flip.",
            styles["body"],
        )
    )
    story.append(P("Object age &amp; promotion", styles["h2"]))
    story.append(
        P(
            "Each survived Minor GC increments object age. After age ≥ threshold (often up to ~15), "
            "object is <b>promoted</b> to Old gen. Some large objects may go directly to Old.",
            styles["body"],
        )
    )
    story.append(P("Old Generation", styles["h2"]))
    story.append(
        P(
            "Holds long-lived objects: caches, app-wide services, pooled objects, survivors of many young GCs. "
            "Collected less often and usually more expensively.",
            styles["body"],
        )
    )
    story.append(P("Allocation lifecycle walkthrough", styles["caption"]))
    story.append(code_block(
        """
void handleRequest() {
    String tmp = new String("req-" + id); // Eden; likely dies in young gen
    User u = findOrCreateUser(id);        // may already be Old if cached
    CACHE.put(id, u);                     // keeps u reachable -> may promote
}                                         // tmp unreachable -> Minor GC food
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
Short-lived:  new → Eden → dies before/at Minor GC → reclaimed cheaply
Long-lived:   new → Eden → Survivor(s) → promote → Old → later Major/Full GC
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("G1 note (modern default on many JDKs)", styles["h2"]))
    story.append(
        P(
            "G1 still has young/old <b>conceptually</b>, but physically splits the heap into many equal "
            "<b>regions</b> (Eden/Survivor/Old/Humongous). Interview answer: explain generations first, "
            "then mention G1 regions.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
java -Xms512m -Xmx2g MyApp
java -XX:NewRatio=2 MyApp               # Old:Young ≈ 2:1
java -XX:SurvivorRatio=8 MyApp          # Eden:each-Survivor related ratio
java -XX:MaxTenuringThreshold=15 MyApp  # age cap before promotion
java -XX:+UseG1GC MyApp
""".strip(
            "\n"
        ),
        styles,
    ))

    # -------------------- 10 --------------------
    story.append(PageBreak())
    story.append(P("10. Minor GC vs Major GC vs Full GC", styles["h1"]))
    story.append(
        make_table(
            ["", "Minor / Young GC", "Major / Old GC", "Full GC"],
            [
                ["Target", "Young (Eden+Survivors)", "Old generation", "Typically whole heap"],
                ["Frequency", "High", "Lower", "Lowest / emergency-ish"],
                ["Cost", "Relatively cheap", "Expensive", "Most expensive"],
                ["Trigger", "Eden full", "Old pressure / policy", "Promotion failure, explicit, etc."],
                ["Live objs", "Copy to Survivor or promote", "Mark/sweep/compact variants", "Broad collection"],
            ],
            styles,
            col_widths=[0.9 * inch, 1.8 * inch, 1.8 * inch, 1.8 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(P("Minor GC steps (copying idea)", styles["caption"]))
    story.append(diagram_block(
        """
1. Brief STW (in many collectors)
2. Find live objects in Eden + from-Survivor
3. Copy into to-Survivor (or promote if old enough / no room)
4. Clear Eden + from-Survivor
5. Flip S0/S1 roles
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        P(
            "<b>Naming caution:</b> “Major GC” is used loosely. Safer interview phrasing: Minor/Young "
            "collects young gen; Old collections are costlier; Full GC usually covers the whole heap. "
            "Under G1 you’ll hear Young / Mixed / Full GC.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
Lots of allocations → frequent Minor GCs → survivors promote → Old fills → Major/Full GC
If short-lived objects are accidentally retained (static maps), they pollute Old gen.
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        recite(
            "Minor GC cleans young gen quickly via copying. Old-gen collections are rarer and heavier. "
            "Full GC generally means whole-heap work. Healthy apps should let most objects die in Minor GC.",
            styles,
        )
    )

    # -------------------- 11 --------------------
    story.append(P("11. Survivor Overflow, Dynamic Age, Large Objects", styles["h1"]))
    story.append(P("Survivor space overflow (premature promotion)", styles["h2"]))
    story.append(
        P(
            "If live objects after Minor GC don’t fit in the <b>to-Survivor</b> space, extras are "
            "<b>promoted to Old immediately</b>, even if still young by age. This pollutes Old gen and "
            "can increase Major/Full GC frequency. Related: <b>promotion failure</b> if Old can’t accept them.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
List<byte[]> live = new ArrayList<>();
for (int i = 0; i < 50_000; i++) {
    live.add(new byte[8_192]); // still reachable at GC time
}
// Sudden wave of live data can overflow Survivor → premature promotion
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Dynamic Age Determination", styles["h2"]))
    story.append(
        P(
            "HotSpot does not only use a fixed “promote at 15.” It maintains an age histogram in Survivor. "
            "If cumulative size of objects at some age occupies a large fraction of Survivor "
            "(target often ~50% via TargetSurvivorRatio), it <b>lowers the effective tenuring threshold</b> "
            "for that collection and promotes earlier.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
-XX:MaxTenuringThreshold=15   # upper age cap
-XX:TargetSurvivorRatio=50    # desired survivor occupancy target
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
Age buckets:
 age1: 10%
 age2: 20%
 age3: 25%   ← cumulative ≥ target (e.g. 50%)
 => effective threshold becomes 3; age ≥ 3 promoted now
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Large objects / Humongous", styles["h2"]))
    story.append(
        P(
            "Huge objects are expensive to copy through Eden/Survivor, so they may <b>bypass young gen</b>.",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Collector context", "Behavior"],
            [
                ["Classic (Parallel etc.)", "May pretenure to Old if ≥ PretenureSizeThreshold (collector-dependent)"],
                ["G1", "Objects &gt; ~½ region are humongous → contiguous humongous regions"],
                ["Why", "Avoid copying whales through the nursery"],
                ["Risk", "Old/humongous pressure &amp; fragmentation even for “temporary” big arrays"],
            ],
            styles,
            col_widths=[1.7 * inch, 4.6 * inch],
        )
    )
    story.append(code_block(
        """
byte[] big = new byte[10_000_000]; // candidate for direct old / humongous path
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
new object
  ├─ very large? ──► Old / Humongous
  └─ normal → Eden → Minor GC
                 ├─ fits & young → Survivor
                 └─ promote reasons:
                      age ≥ threshold
                      dynamic age determination
                      survivor overflow
""".strip(
            "\n"
        ),
        styles,
    ))

    # -------------------- 12 --------------------
    story.append(PageBreak())
    story.append(P("12. Why Java GC Handles Circular References (vs C++)", styles["h1"]))
    story.append(
        P(
            "Java’s primary collectors are <b>tracing / reachability</b> collectors, not plain reference "
            "counting. An object is live if reachable from <b>GC roots</b>. Cycles are fine.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
class Node { Node next; }

Node a = new Node();
Node b = new Node();
a.next = b;
b.next = a;   // circular reference
a = null;
b = null;     // no root reaches the cycle → BOTH collectable
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
Root
 │
 ▼
[A] ──► [B]
 ▲       │
 └───────┘     If roots don't reach A/B → cycle is garbage → freed
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        make_table(
            ["", "Java", "C++ (typical contrast)"],
            [
                ["Who frees?", "GC", "You / RAII / smart pointers"],
                ["Cycles", "Tracing GC reclaims", "shared_ptr cycles leak unless weak_ptr"],
                ["Safety", "No manual delete UAF/double-free on managed objs", "Classic bug classes exist"],
                ["Tradeoff", "GC pauses / CPU / memory overhead", "Deterministic cleanup, more manual burden"],
            ],
            styles,
            col_widths=[1.1 * inch, 2.6 * inch, 2.6 * inch],
        )
    )
    story.append(
        P(
            "Java can still “leak” via <b>unintended strong roots</b>: static maps, caches, listeners, "
            "ThreadLocals. GC only frees unreachable objects.",
            styles["body"],
        )
    )
    story.append(
        recite(
            "Java GC frees unreachable objects even with circular references because it traces from GC "
            "roots. C++ shared_ptr cycles need weak_ptr or clear ownership. Say tradeoffs, not “Java always wins.”",
            styles,
        )
    )

    # -------------------- 13 --------------------
    story.append(P("13. Reference Types — Strong, Soft, Weak, Phantom", styles["h1"]))
    story.append(
        P(
            "GC cares about reference <b>strength</b>. Strength order: "
            "<b>Strong &gt; Soft &gt; Weak &gt; Phantom</b>. Special refs are in <font face='Courier'>java.lang.ref</font>.",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Type", "Prevents GC?", "get()", "Typical use"],
            [
                ["Strong", "Yes", "Normal reference", "Almost all application objects"],
                ["Soft", "Until memory pressure", "Object or null", "Memory-sensitive caches"],
                ["Weak", "No", "Object or null", "WeakHashMap, ephemeral associations"],
                ["Phantom", "No", "Always null", "Post-GC cleanup via ReferenceQueue"],
            ],
            styles,
            col_widths=[0.9 * inch, 1.5 * inch, 1.3 * inch, 2.6 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(P("Strong", styles["h2"]))
    story.append(code_block(
        """
Object obj = new Object(); // strong
obj = null;                // eligible if no other strong path from roots
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Soft", styles["h2"]))
    story.append(code_block(
        """
SoftReference<byte[]> soft = new SoftReference<>(new byte[1024 * 1024]);
byte[] data = soft.get(); // may be non-null now
// under heap pressure, GC may clear soft refs before OOME
data = soft.get();        // may become null
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Weak + WeakHashMap", styles["h2"]))
    story.append(code_block(
        """
Object strong = new Object();
WeakReference<Object> weak = new WeakReference<>(strong);
strong = null;            // only weak left → collectable next GC
Object o = weak.get();    // often null after GC

Map<Object, String> map = new WeakHashMap<>();
Object key = new Object();
map.put(key, "meta");
key = null;               // entry can disappear after GC (weak keys)
// Trap: values are strong unless also wrapped weakly
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Phantom + ReferenceQueue", styles["h2"]))
    story.append(code_block(
        """
ReferenceQueue<Object> queue = new ReferenceQueue<>();
Object obj = new Object();
PhantomReference<Object> phantom = new PhantomReference<>(obj, queue);
obj = null;
// after object becomes phantom-reachable, ref is enqueued
// phantom.get() always null — cannot revive object
// use queue notification for native/off-heap cleanup (better than finalize)
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(diagram_block(
        """
Strongly reachable → not collected
Softly reachable   → may clear under memory pressure
Weakly reachable   → collectable (typically next GC)
Phantom reachable  → enqueued for cleanup; get() is null
Unreachable        → reclaim memory
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        intuition(
            "Must keep while in use → Strong. Nice to keep if RAM allows → Soft. "
            "Keep only while someone else needs it → Weak. Need death notification → Phantom + queue.",
            styles,
        )
    )

    # -------------------- 14 --------------------
    story.append(PageBreak())
    story.append(P("14. GC Algorithms — Mark &amp; Sweep, Mark Compact, Copying", styles["h1"]))
    story.append(
        P(
            "All three find live data from GC roots. They differ in how they reclaim and arrange memory. "
            "Production JVMs are hybrids.",
            styles["body"],
        )
    )
    story.append(P("Mark and Sweep", styles["h2"]))
    story.append(
        P(
            "<b>Mark:</b> trace from roots; mark reachable objects.<br/>"
            "<b>Sweep:</b> free unmarked objects onto a free list.<br/>"
            "Does not move objects → leaves <b>fragmentation</b> holes.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
Before: [A][D][B][E][C]
After:  [A][ ][B][ ][C]   ← gaps remain
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Mark Compact", styles["h2"]))
    story.append(
        P(
            "Mark live objects, then <b>slide them together</b> to create contiguous free space, updating "
            "references. Avoids fragmentation; more expensive because objects move.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
Before: [A][ ][B][ ][C][ ]
After:  [A][B][C][        ]   ← one free region
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Copying collection", styles["h2"]))
    story.append(
        P(
            "Split space into From/To. Copy only live objects From → To (compacted automatically), "
            "discard From, flip roles. Excellent when most objects are dead; needs extra space. "
            "This is why Young gen uses Eden/Survivor copying.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
From: [A][g][B][g][C]     To: [        ]
                 │ copy live
From: discarded            To: [A][B][C]
then flip From ↔ To
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(
        make_table(
            ["Algorithm", "Moves objs?", "Fragmentation", "Extra space", "Best when"],
            [
                ["Mark &amp; Sweep", "No", "Yes", "Low", "Baseline tracing reclaim"],
                ["Mark Compact", "Yes", "No", "Low–moderate", "Many live objs; need contiguous free"],
                ["Copying", "Yes", "No", "High (~2×)", "Mostly garbage (young gen)"],
            ],
            styles,
            col_widths=[1.2 * inch, 0.9 * inch, 1.1 * inch, 1.1 * inch, 2.0 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        P(
            "<b>HotSpot glue:</b> Young/Minor GC ≈ copying among Eden/Survivors. Old gen historically uses "
            "mark-sweep/compact variants. G1 evacuates live objects from selected regions (copying-like) "
            "after marking decides which regions are worth collecting.",
            styles["body"],
        )
    )

    # -------------------- 15 --------------------
    story.append(P("15. StackOverflowError &amp; OutOfMemoryError Experiments", styles["h1"]))
    story.append(
        make_table(
            ["", "StackOverflowError", "OutOfMemoryError"],
            [
                ["Area", "Thread stack", "Heap / Metaspace / native (see message)"],
                ["Cause", "Too deep call chain / recursion", "Too much retained live data / too small limit"],
                ["Scope", "That thread", "JVM-wide for heap"],
                ["Config", "-Xss", "-Xmx / MaxMetaspaceSize / etc."],
            ],
            styles,
            col_widths=[1.0 * inch, 2.65 * inch, 2.65 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(P("Experiment: StackOverflowError", styles["h2"]))
    story.append(code_block(
        """
public class StackOverflowDemo {
    static int depth = 0;
    public static void main(String[] args) {
        try { recurse(); }
        catch (StackOverflowError e) {
            System.out.println("SOE at depth ≈ " + depth);
        }
    }
    static void recurse() { depth++; recurse(); }
}

# Depth changes with stack size:
java -Xss256k StackOverflowDemo
java -Xss2m   StackOverflowDemo
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Experiment: per-thread isolation", styles["caption"]))
    story.append(code_block(
        """
Runnable bomb = () -> {
    try { recurse(); }
    catch (StackOverflowError e) {
        System.out.println(Thread.currentThread().getName() + " overflowed");
    }
};
new Thread(bomb, "T1").start();
new Thread(bomb, "T2").start();
// one thread's SOE does not kill the other thread's stack
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Experiment: Heap OutOfMemoryError", styles["h2"]))
    story.append(code_block(
        """
public class HeapOomDemo {
    public static void main(String[] args) {
        List<byte[]> sink = new ArrayList<>(); // retains strong refs
        try {
            while (true) {
                sink.add(new byte[1024 * 1024]); // 1MB
            }
        } catch (OutOfMemoryError e) {
            System.out.println("OOME after ~" + sink.size() + " MB retained");
        }
    }
}

java -Xmx64m HeapOomDemo
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Contrast: allocations without retention usually survive", styles["caption"]))
    story.append(code_block(
        """
for (int i = 0; i < 100_000; i++) {
    byte[] tmp = new byte[1024 * 1024]; // becomes unreachable next iteration
}
// With -Xmx64m this often completes because GC can reclaim
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Read the OOME message", styles["caption"]))
    story.append(
        make_table(
            ["Message", "Meaning"],
            [
                ["Java heap space", "Object heap exceeded (-Xmx) / retained live set too big"],
                ["Metaspace", "Class metadata pressure / classloader leak"],
                ["Direct buffer memory", "Off-heap NIO buffers"],
                ["Unable to create new native thread", "OS/thread limits — not Java heap"],
                ["GC overhead limit exceeded", "GC thrashing, reclaiming almost nothing"],
            ],
            styles,
            col_widths=[2.2 * inch, 4.1 * inch],
        )
    )
    story.append(
        recite(
            "SOE = private stack exhausted (usually recursion), controlled by -Xss. "
            "OOME Java heap space = shared heap cannot hold reachable objects under -Xmx. "
            "Allocation volume alone doesn’t OOM — retained reachability does.",
            styles,
        )
    )

    # -------------------- 16 --------------------
    story.append(PageBreak())
    story.append(P("16. Quick Cheat Sheet &amp; Recite Bank", styles["h1"]))
    story.append(P("One-liners", styles["h2"]))
    story.append(
        make_table(
            ["Topic", "Say this"],
            [
                ["Stack isolation", "Each thread has a private stack; locals need no sync; heap objects may."],
                ["Frame", "Locals + operand stack + frame data; push on call, pop on return."],
                ["PC", "Per-thread bytecode bookmark; undefined in native code."],
                ["Metaspace", "Class metadata/statics/bytecode; -XX:MaxMetaspaceSize; was PermGen."],
                ["String pool", "Literals reused; new String makes distinct object; == is identity."],
                ["Young gen", "Eden + two Survivors; most objects die here via Minor GC copying."],
                ["Promotion", "Age threshold, dynamic age, survivor overflow, or large/humongous path."],
                ["Soft vs Weak", "Soft: clear under pressure. Weak: don’t keep alive; WeakHashMap keys."],
                ["Phantom", "get() always null; ReferenceQueue for post-mortem cleanup."],
                ["Mark Sweep", "Trace + free; fragments."],
                ["Mark Compact", "Trace + slide live objects; no fragmentation."],
                ["Copying", "Copy live to empty space; great when mostly dead; young gen."],
                ["SOE vs OOME", "Stack vs heap/metaspace; -Xss vs -Xmx; per-thread vs JVM-wide."],
            ],
            styles,
            col_widths=[1.3 * inch, 5.0 * inch],
        )
    )
    story.append(Spacer(1, 8))
    story.append(P("Flags worth memorizing", styles["h2"]))
    story.append(code_block(
        """
-Xms / -Xmx              heap initial / max
-Xss                     per-thread stack size
-XX:MaxMetaspaceSize     class metadata cap
-XX:NewRatio             Old:Young ratio
-XX:SurvivorRatio        Eden vs Survivor sizing relationship
-XX:MaxTenuringThreshold promotion age cap
-XX:TargetSurvivorRatio  dynamic aging occupancy target
-XX:+UseG1GC             G1 collector
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(P("Decision tree", styles["caption"]))
    story.append(diagram_block(
        """
Deep recursion / giant call chain?           → StackOverflowError (-Xss / iterate)
Too many reachable objects / tiny heap?      → OOME Java heap space (-Xmx / fix leak)
Too many classes / classloader leak?         → OOME Metaspace
Need cache that yields under pressure?       → SoftReference
Associate data only while key lives?         → WeakHashMap / WeakReference
Native resource cleanup after GC?            → PhantomReference + ReferenceQueue
Most objects short-lived?                    → Healthy Minor GC / copying young gen
""".strip(
            "\n"
        ),
        styles,
    ))
    story.append(Spacer(1, 8))
    story.append(
        P(
            "End of revision notes — re-sketch the JVM memory map from memory, then explain one GC "
            "algorithm and one OOME experiment out loud.",
            styles["body"],
        )
    )

    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
