#!/usr/bin/env python3
"""Generate Java Collections + Streams revision PDF."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, PageBreak, Spacer

from pdf_common import (
    MARGIN, make_styles, P, code_block, diagram_block, intuition, recite,
    make_table, cover, make_header_footer,
)


def build():
    styles = make_styles()
    out = Path("/workspace/notes/Java_Collections_and_Streams_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
        title="Java Collections and Streams Revision Notes",
        author="Interview Prep 2026",
    )
    story = []
    cover(
        story, styles,
        "JAVA COLLECTIONS<br/>&amp; STREAMS",
        "Interview Deep Dive Revision Notes",
        "Hierarchy | HashMap Internals | ConcurrentHashMap | Streams | Collectors",
        "Detailed notes with intuitions, diagrams, code, traps, and recite paragraphs.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "PART A — Collections Framework",
        "1. Collection Hierarchy",
        "2. List — ArrayList vs LinkedList",
        "3. HashMap Internals",
        "4. HashMap vs Hashtable vs ConcurrentHashMap",
        "5. LinkedHashMap, TreeMap, LRU Cache",
        "6. Set = Map Under the Hood",
        "7. equals/hashCode &amp; Mutable Keys",
        "8. Fail-Fast vs Fail-Safe",
        "9. Comparable vs Comparator",
        "10. ArrayDeque &amp; Complexity Cheat Sheet",
        "PART B — Streams",
        "11. Stream Mental Model",
        "12. Intermediate vs Terminal",
        "13. Operations + flatMap",
        "14. Collectors Deep Dive",
        "15. Parallel Streams, Optional, Primitive Streams",
        "16. Recite Bank",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ===== 1 =====
    story.append(P("1. Collection Hierarchy", styles["h1"]))
    story.append(diagram_block("""
                    Iterable
                       |
                   Collection
          +------------+------------+
        List          Set          Queue
          |             |             |
   ArrayList      HashSet      PriorityQueue
   LinkedList     TreeSet      ArrayDeque
   Vector         LinkedHashSet

                      Map  (SEPARATE — NOT a Collection!)
                       |
          +------------+------------+
      HashMap      TreeMap      LinkedHashMap
          |
      Hashtable, ConcurrentHashMap
""".strip("\n"), styles))
    story.append(P(
        "<b>Interview trap #1:</b> <font face='Courier'>Map</font> does <b>not</b> extend "
        "<font face='Courier'>Collection</font>. It is a separate key-value hierarchy.",
        styles["body"],
    ))

    # ===== 2 =====
    story.append(P("2. List — ArrayList vs LinkedList", styles["h1"]))
    story.append(code_block("""
List<Integer> arrayList = new ArrayList<>();   // resizable array
List<Integer> linkedList = new LinkedList<>();  // doubly-linked list
""".strip("\n"), styles))
    story.append(make_table(
        ["Operation", "ArrayList", "LinkedList"],
        [
            ["get(index)", "O(1)", "O(n) traverse"],
            ["add(end)", "O(1) amortized", "O(1)"],
            ["add/remove middle", "O(n) shifts", "O(n) find + O(1) link"],
            ["Memory", "Low (array)", "High (2 pointers/node)"],
            ["Cache locality", "Good (contiguous)", "Poor (scattered)"],
        ],
        styles, col_widths=[1.6 * inch, 2.3 * inch, 2.4 * inch],
    ))
    story.append(Spacer(1, 5))
    story.append(P(
        "ArrayList grows ~1.5× when full (<font face='Courier'>old + old&gt;&gt;1</font>), then "
        "<font face='Courier'>Arrays.copyOf</font> — geometric growth keeps amortized add O(1). "
        "Old array becomes GC garbage (often Eden).",
        styles["body"],
    ))
    story.append(intuition(
        "Prefer ArrayList almost always. LinkedList rarely wins; ArrayDeque usually beats LinkedList "
        "for stack/queue use cases.",
        styles,
    ))

    # ===== 3 =====
    story.append(P("3. HashMap Internals — Know Cold", styles["h1"]))
    story.append(diagram_block("""
HashMap = array of buckets (Node<K,V>[] table)

table[0] -> null
table[1] -> Node(A) -> Node(E) -> null   (collision chain)
table[2] -> Node(B) -> null
""".strip("\n"), styles))
    story.append(P("put() steps", styles["caption"]))
    story.append(code_block("""
1. hash = hash(key.hashCode())          // re-hash to spread bits
2. index = hash & (table.length - 1)    // power-of-2 capacity trick
3. empty bucket -> place node
4. collision -> equals() walk chain; overwrite or append
   if chain length >= 8 AND capacity >= 64 -> Red-Black Tree (Java 8+)
   if shrinks below 6 -> untreeify back to list
""".strip("\n"), styles))
    story.append(P(
        "<b>Why <font face='Courier'>hash &amp; (n-1)</font>?</b> Faster than <font face='Courier'>%</font>; "
        "valid because capacity is always a power of 2 (default 16).",
        styles["body"],
    ))
    story.append(P("hashCode() + equals() contract", styles["h2"]))
    story.append(code_block("""
// If a.equals(b) then a.hashCode()==b.hashCode() MUST hold.
// Reverse is NOT required (collisions OK).
// hashCode must be consistent while equals fields don't change.

class BadPoint {
  // overrides equals but NOT hashCode -> BUG
}
map.put(new BadPoint(1,2), "hello");
map.get(new BadPoint(1,2)); // NULL — wrong bucket, equals never runs
""".strip("\n"), styles))
    story.append(intuition(
        "hashCode chooses the bucket; equals chooses the node inside it. Wrong hashCode = searching "
        "the wrong room entirely.",
        styles,
    ))
    story.append(P(
        "Treeification protects against hash-flooding DoS (worst case O(log n) instead of O(n)). "
        "Resize when size &gt; capacity * loadFactor (default 0.75): capacity doubles, all entries rehashed.",
        styles["body"],
    ))
    story.append(code_block("Map<String,Integer> map = new HashMap<>(100); // pre-size to avoid rehashes", styles))

    # ===== 4 =====
    story.append(PageBreak())
    story.append(P("4. HashMap vs Hashtable vs ConcurrentHashMap", styles["h1"]))
    story.append(P("HashMap — no thread safety", styles["h2"]))
    story.append(code_block("""
map.put(null, 100);  // one null key allowed (internally hash(null)=0)
map.put("b", null);  // multiple null values OK
// Concurrent puts can lose updates / corrupt structure
// Java 7: concurrent resize could form circular list -> infinite loop / 100% CPU
""".strip("\n"), styles))
    story.append(P("Hashtable — coarse lock (legacy)", styles["h2"]))
    story.append(diagram_block("""
Every method is synchronized on the WHOLE object:
Thread A put(bucket5) holds lock -> Thread B get(bucket20) BLOCKED
Null keys/values -> NPE (get() null means absent; no ambiguity allowed)
Collections.synchronizedMap(new HashMap<>()) has the same coarse bottleneck
""".strip("\n"), styles))
    story.append(P("ConcurrentHashMap — fine-grained + CAS", styles["h2"]))
    story.append(P(
        "Java 7: segment locks (default 16). Java 8+: <b>per-bin locking + CAS</b>.",
        styles["body"],
    ))
    story.append(code_block("""
put() simplified (Java 8+):
1. find bucket
2. if EMPTY -> CAS insert (lock-free, no blocking)
3. if NOT empty -> synchronize only on THAT bucket head
   other buckets unaffected
get() never locks — volatile-backed reads
size() may be slightly approximate under heavy concurrent mods (CounterCell striping)
No null keys/values — concurrent ambiguity: null from get could mean absent OR
concurrently removed (containsKey+get is racy)
""".strip("\n"), styles))
    story.append(make_table(
        ["", "HashMap", "Hashtable", "ConcurrentHashMap"],
        [
            ["Thread-safe?", "No", "Yes (1 lock)", "Yes (per-bin + CAS)"],
            ["Nulls?", "1 null key, null vals", "No", "No"],
            ["Reads block?", "N/A", "Yes", "No"],
            ["Iterator", "Fail-fast", "Fail-fast", "Weakly consistent"],
            ["Status", "Single-thread default", "Legacy", "Concurrent default"],
        ],
        styles, col_widths=[1.15 * inch, 1.55 * inch, 1.55 * inch, 2.0 * inch],
    ))
    story.append(Spacer(1, 5))
    story.append(code_block("""
// Demo: HashMap under concurrency often size < 10000; CHM stays correct
Map<Integer,Integer> unsafe = new HashMap<>();
Map<Integer,Integer> safe = new ConcurrentHashMap<>();
""".strip("\n"), styles))
    story.append(recite(
        "HashMap has no concurrency safety. Hashtable locks the entire map (coarse). "
        "ConcurrentHashMap locks per bucket and uses CAS for empty inserts; reads never block. "
        "CHM bans nulls due to concurrent ambiguity, not just legacy get() design.",
        styles,
    ))

    # ===== 5 =====
    story.append(P("5. LinkedHashMap, TreeMap, LRU", styles["h1"]))
    story.append(code_block("""
HashMap       — no order
LinkedHashMap — insertion order (or access order)
TreeMap       — sorted keys (Red-Black Tree, O(log n))

// LRU Cache
class LRUCache<K,V> extends LinkedHashMap<K,V> {
    private final int capacity;
    LRUCache(int capacity) {
        super(capacity, 0.75f, true); // access-order
        this.capacity = capacity;
    }
    protected boolean removeEldestEntry(Map.Entry<K,V> e) {
        return size() > capacity;
    }
}
""".strip("\n"), styles))

    # ===== 6 =====
    story.append(P("6. Set = Map Under the Hood", styles["h1"]))
    story.append(code_block("""
// HashSet stores elements as HashMap KEYS with a dummy PRESENT value
public boolean add(E e) { return map.put(e, PRESENT) == null; }
// LinkedHashSet -> LinkedHashMap; TreeSet -> TreeMap
""".strip("\n"), styles))
    story.append(intuition("A Set is a Map where you only care about keys — same hashCode/equals rules.", styles))

    # ===== 7 =====
    story.append(P("7. Mutable Keys Danger", styles["h1"]))
    story.append(code_block("""
List<Integer> key = new ArrayList<>(List.of(1,2,3));
map.put(key, "value");
key.add(4);          // hashCode changed after insert
map.get(key);        // often NULL — lost in wrong bucket
// Prefer immutable keys: String, Integer, records
""".strip("\n"), styles))

    # ===== 8 =====
    story.append(P("8. Fail-Fast vs Fail-Safe", styles["h1"]))
    story.append(code_block("""
for (Integer i : list) {
  if (i == 2) list.remove(i); // ConcurrentModificationException (modCount)
}
// Correct:
list.removeIf(i -> i == 2);
// or Iterator.remove()

CopyOnWriteArrayList / ConcurrentHashMap iterators: fail-safe / weakly consistent
— no CME; may not see latest updates
""".strip("\n"), styles))

    # ===== 9 =====
    story.append(P("9. Comparable vs Comparator", styles["h1"]))
    story.append(code_block("""
class Employee implements Comparable<Employee> {
  public int compareTo(Employee o) { return Integer.compare(salary, o.salary); }
}
Comparator<Employee> byName = Comparator.comparing(e -> e.name).thenComparing(e -> e.age);
""".strip("\n"), styles))
    story.append(intuition(
        "Comparable = one natural order inside the class. Comparator = many external orderings.",
        styles,
    ))

    # ===== 10 =====
    story.append(P("10. ArrayDeque &amp; Complexity Cheat Sheet", styles["h1"]))
    story.append(code_block("""
Deque<Integer> stack = new ArrayDeque<>(); // prefer over legacy Stack
Deque<Integer> queue = new ArrayDeque<>(); // prefer over LinkedList as Queue
""".strip("\n"), styles))
    story.append(make_table(
        ["Structure", "get", "add", "remove", "contains"],
        [
            ["ArrayList", "O(1)", "O(1) amort.", "O(n)", "O(n)"],
            ["LinkedList", "O(n)", "O(1) ends", "O(1) ends*", "O(n)"],
            ["HashMap/Set", "O(1) avg", "O(1) avg", "O(1) avg", "O(1) avg"],
            ["TreeMap/Set", "O(log n)", "O(log n)", "O(log n)", "O(log n)"],
            ["ArrayDeque", "O(1) ends", "O(1) ends", "O(1) ends", "O(n)"],
        ],
        styles, col_widths=[1.3 * inch, 1.1 * inch, 1.2 * inch, 1.3 * inch, 1.2 * inch],
    ))

    # ===== STREAMS =====
    story.append(PageBreak())
    story.append(P("11. What Is a Stream? (Mental Model)", styles["h1"]))
    story.append(P(
        "A Stream is <b>not</b> a data structure — it does not store elements. It is a "
        "<b>lazy pipeline</b> of operations computed on demand.",
        styles["body"],
    ))
    story.append(code_block("""
List<String> result = names.stream()
    .filter(n -> n.length() > 3)
    .map(String::toUpperCase)
    .collect(Collectors.toList());
""".strip("\n"), styles))
    story.append(diagram_block("""
List (warehouse) -> .stream() -> filter -> map -> collect (terminal runs everything)
Conveyor belt, not warehouse. Nothing executes until terminal op.
""".strip("\n"), styles))

    story.append(P("12. Intermediate vs Terminal", styles["h1"]))
    story.append(code_block("""
Stream<String> stream = names.stream()
    .filter(n -> { System.out.println("Filtering: " + n); return n.length() > 3; })
    .map(n -> { System.out.println("Mapping: " + n); return n.toUpperCase(); });
System.out.println("Nothing printed yet!"); // TRUE
stream.collect(Collectors.toList()); // NOW runs element-by-element
// Bob filtered out never reaches map
""".strip("\n"), styles))
    story.append(make_table(
        ["Type", "Examples", "Behavior"],
        [
            ["Intermediate", "filter, map, sorted, distinct, limit, skip, flatMap, peek", "Lazy; returns Stream"],
            ["Terminal", "collect, forEach, reduce, count, anyMatch, findFirst", "Eager; triggers run"],
        ],
        styles, col_widths=[1.2 * inch, 3.4 * inch, 1.7 * inch],
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "<b>Trap:</b> stream consumed once — second terminal op → "
        "<font face='Courier'>IllegalStateException</font>.",
        styles["body"],
    ))

    story.append(P("13. Operations + flatMap", styles["h1"]))
    story.append(code_block("""
nums.stream().filter(n -> n > 3)...
nums.stream().map(n -> n * n)...          // 1-to-1
nums.stream().flatMap(List::stream)...    // 1-to-many then FLATTEN
// map(List::stream) => Stream<Stream<Integer>> (still nested)
// flatMap             => Stream<Integer>

sentences.stream().flatMap(s -> Arrays.stream(s.split(" ")))...
""".strip("\n"), styles))
    story.append(intuition(
        "map transforms 1→1. flatMap transforms 1→many streams, then merges into one flat stream.",
        styles,
    ))
    story.append(code_block("""
int sum = nums.stream().reduce(0, (acc, curr) -> acc + curr);
// identity 0 = start value AND empty-stream fallback
Optional<Integer> max = nums.stream().reduce(Integer::max);
""".strip("\n"), styles))

    story.append(P("14. Collectors Deep Dive", styles["h1"]))
    story.append(code_block("""
Collectors.groupingBy(Employee::getDepartment)
Collectors.groupingBy(Employee::getDepartment, Collectors.counting())
Collectors.groupingBy(..., Collectors.averagingInt(Employee::getSalary))
Collectors.partitioningBy(e -> e.getSalary() > 80000) // always true/false keys
Collectors.toMap(Employee::getName, Employee::getSalary)
Collectors.joining(", ", "[", "]")

// toMap duplicate keys throw IllegalStateException — provide merge fn:
Collectors.toMap(Employee::getDepartment, Employee::getSalary, Integer::sum)
""".strip("\n"), styles))
    story.append(P(
        "<b>groupingBy</b> = arbitrary groups. <b>partitioningBy</b> = exactly two boolean groups "
        "(both keys always present).",
        styles["body"],
    ))

    story.append(PageBreak())
    story.append(P("15. Parallel Streams, Optional, Primitive Streams", styles["h1"]))
    story.append(P("Parallel traps", styles["h2"]))
    story.append(code_block("""
nums.parallelStream()... // ForkJoinPool.commonPool()
// Not always faster (small data overhead)
// Order not guaranteed unless forEachOrdered
// BAD: shared ArrayList add from parallel forEach (race)
// GOOD: collect(Collectors.toList())
// Default to sequential unless measured CPU-bound large workload
""".strip("\n"), styles))
    story.append(P("Optional", styles["h2"]))
    story.append(code_block("""
Optional<Integer> max = nums.stream().max(Integer::compareTo);
max.ifPresent(v -> ...);
max.orElse(-1);
max.orElseThrow(...);
// Forces explicit empty handling vs returning null
""".strip("\n"), styles))
    story.append(P("Primitive streams", styles["h2"]))
    story.append(code_block("""
nums.stream().mapToInt(Integer::intValue).sum(); // avoid boxing heap objects
IntStream.range(1,5); IntStream.rangeClosed(1,5);
IntSummaryStatistics stats = IntStream.of(5,3,8).summaryStatistics();
""".strip("\n"), styles))
    story.append(intuition(
        "Boxed Integer/Long/Double are heap objects (GC cost). IntStream/LongStream/DoubleStream "
        "keep values unboxed — links to memory notes.",
        styles,
    ))
    story.append(make_table(
        ["", "Loops", "Streams"],
        [
            ["Simple ops", "Fine", "Declarative"],
            ["Complex chains", "Messy", "Clean stages"],
            ["Small data perf", "Slightly faster", "Lambda/boxing overhead"],
            ["Parallelism", "Manual", "parallelStream()"],
            ["break-style exit", "Native", "findFirst/anyMatch/limit"],
        ],
        styles, col_widths=[1.5 * inch, 2.4 * inch, 2.4 * inch],
    ))

    story.append(P("16. Recite Bank", styles["h1"]))
    story.append(recite(
        "Collections split into Collection (List/Set/Queue) and separate Map. ArrayList is the default "
        "list. HashMap is power-of-2 buckets with hash&(n-1), list→tree at 8, resize at load 0.75; "
        "correctness needs hashCode/equals. ConcurrentHashMap uses per-bin locks + CAS; Hashtable is "
        "legacy coarse locking. HashSet is a HashMap of keys.",
        styles,
    ))
    story.append(recite(
        "A Stream is a lazy pipeline, not storage. Intermediate ops build the pipeline; terminal ops "
        "run it element-by-element. flatMap flattens. groupingBy/partitioningBy/toMap are interview "
        "hotspots. Consume once. Prefer sequential; parallel only for large CPU-bound stateless work.",
        styles,
    ))

    doc.build(
        story,
        onFirstPage=make_header_footer(
            "Java Collections & Streams Revision Notes",
            "SDE Interview Prep  |  Collections  |  HashMap  |  Streams",
        ),
        onLaterPages=make_header_footer(
            "Java Collections & Streams Revision Notes",
            "SDE Interview Prep  |  Collections  |  HashMap  |  Streams",
        ),
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
