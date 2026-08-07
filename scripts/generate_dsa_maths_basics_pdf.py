#!/usr/bin/env python3
"""Generate DSA Maths Basics revision PDF."""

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
    out = Path("/workspace/notes/DSA_Maths_Basics_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="DSA Maths Basics Revision Notes",
        author="Interview Prep 2026",
    )

    story = []
    cover(
        story,
        styles,
        "DSA MATHS BASICS<br/>REVISION NOTES",
        "Building-block formulas &amp; patterns for interviews",
        "GCD/LCM | Primes &amp; Sieve | Modular Arithmetic | Bits | nCr | Overflow",
        "Small concepts that trip people under pressure — formulas, intuition, C++ snippets.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "1. GCD — Euclidean Algorithm (Deep Dive)",
        "2. Does order of a and b matter?",
        "3. LCM from GCD",
        "4. Prime Check",
        "5. Sieve of Eratosthenes",
        "6. Prime Factorization",
        "7. Modular Arithmetic &amp; Fast Power",
        "8. Bit Manipulation Basics",
        "9. Combinatorics — Factorial &amp; nCr",
        "10. Overflow Awareness",
        "11. Quick Reference Table &amp; Recite Bank",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ===== 1 GCD =====
    story.append(P("1. GCD — Euclidean Algorithm (Deep Dive)", styles["h1"]))
    story.append(
        P(
            "GCD (Greatest Common Divisor) of two integers is the largest positive integer that "
            "divides both without remainder.",
            styles["body"],
        )
    )
    story.append(intuition(
        "Key fact: gcd(a, b) = gcd(b, a % b). Any common divisor of a and b also divides a % b "
        "(remainder after removing multiples of b from a). Keep replacing until b becomes 0 — "
        "then a is the GCD.",
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
int gcd(int a, int b) {
    if (b == 0) return a;
    return gcd(b, a % b);
}

// Built-ins:
#include <numeric>
int g1 = __gcd(a, b);  // GCC built-in
int g2 = std::gcd(a, b); // C++17, <numeric>
""".strip("\n"),
        styles,
    ))
    story.append(P("Worked example: gcd(48, 18)", styles["caption"]))
    story.append(diagram_block(
        """
Step 1: gcd(48, 18)   48 % 18 = 12   → gcd(18, 12)
Step 2: gcd(18, 12)   18 % 12 = 6    → gcd(12, 6)
Step 3: gcd(12, 6)    12 % 6  = 0    → gcd(6, 0)
Step 4: gcd(6, 0)     b == 0         → return 6

Sanity: common factors of 48 & 18 include 6 → largest = 6 ✓
""".strip("\n"),
        styles,
    ))
    story.append(P("Another example: gcd(1071, 462)", styles["caption"]))
    story.append(diagram_block(
        """
gcd(1071, 462): 1071 % 462 = 147  → gcd(462, 147)
gcd(462, 147):  462 % 147  = 21   → gcd(147, 21)
gcd(147, 21):   147 % 21   = 0    → gcd(21, 0) → 21
""".strip("\n"),
        styles,
    ))
    story.append(P("Subtraction view (intuition) vs modulo (efficient)", styles["h2"]))
    story.append(
        P(
            "Naive idea: repeatedly subtract the smaller from the larger. "
            "<font face='Courier'>a % b</font> batches all those subtractions into one step — "
            "same math, much faster.",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
Subtraction (slow intuition):
  48-18=30, 30-18=12 → gcd(18,12)
  18-12=6 → gcd(12,6) → ... → 6

Modulo = those repeated subtractions done in ONE operation.
""".strip("\n"),
        styles,
    ))
    story.append(
        P(
            "<b>Complexity:</b> O(log(min(a,b))). Worst case resembles consecutive Fibonacci numbers "
            "(remainders shrink slowly), but every couple of steps the smaller value still drops "
            "enough for a logarithmic bound.",
            styles["body"],
        )
    )
    story.append(recite(
        "Euclidean algorithm replaces (a,b) with (b, a%b) until remainder is 0; the other number "
        "is the GCD. Common divisors are preserved at each step. Runs in O(log min(a,b)).",
        styles,
    ))

    # ===== 2 ORDER =====
    story.append(PageBreak())
    story.append(P("2. Does Order of a and b Matter?", styles["h1"]))
    story.append(
        P(
            "<b>No.</b> GCD is commutative: gcd(a,b) = gcd(b,a). The algorithm also "
            "<b>self-corrects</b> if you pass them “backwards.”",
            styles["body"],
        )
    )
    story.append(diagram_block(
        """
gcd(12, 18):
  → gcd(18, 12%18=12) → gcd(18,12) → gcd(12,6) → gcd(6,0) → 6

gcd(18, 12):
  → gcd(12, 18%12=6) → gcd(12,6) → gcd(6,0) → 6

If a < b initially:
gcd(5, 20) → gcd(20, 5%20=5) → gcd(20,5)  // effectively swapped in one step
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "When a &lt; b, a % b equals a (b fits zero times). So the next call flips the pair into "
        "the natural larger/smaller order automatically — no need to swap manually.",
        styles,
    ))
    story.append(recite(
        "Order doesn’t matter — GCD is commutative, and Euclidean self-corrects on the first "
        "step when a < b because a % b becomes a.",
        styles,
    ))

    # ===== 3 LCM =====
    story.append(P("3. LCM from GCD", styles["h1"]))
    story.append(
        P(
            "Formula: <font face='Courier'>lcm(a,b) = (a / gcd(a,b)) * b</font> "
            "(equivalently (a*b)/gcd, but watch overflow).",
            styles["body"],
        )
    )
    story.append(code_block(
        """
long long lcm(int a, int b) {
    return (long long)a / gcd(a, b) * b;  // divide FIRST to reduce overflow risk
}
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "Divide by gcd before multiplying. a*b may overflow int even when the final LCM fits. "
        "Say this out loud in interviews — looks careful and avoids silent WA.",
        styles,
    ))

    # ===== 4 PRIME =====
    story.append(P("4. Prime Check", styles["h1"]))
    story.append(code_block(
        """
bool isPrime(int n) {
    if (n < 2) return false;
    for (int i = 2; (long long)i * i <= n; i++) {
        if (n % i == 0) return false;
    }
    return true;
}
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "Loop only to √n. If n has a factor &gt; √n, it must also have a complementary factor "
        "&lt; √n. No small factor ⇒ no large factor either. Complexity O(√n).",
        styles,
    ))

    # ===== 5 SIEVE =====
    story.append(P("5. Sieve of Eratosthenes", styles["h1"]))
    story.append(
        P(
            "Find <b>all</b> primes ≤ n efficiently. Prefer this over repeated isPrime when you "
            "need many primes up to a bound.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
vector<bool> sieve(int n) {
    vector<bool> isComposite(n + 1, false);
    isComposite[0] = isComposite[1] = true;

    for (int i = 2; (long long)i * i <= n; i++) {
        if (!isComposite[i]) {
            for (int j = i * i; j <= n; j += i)  // start at i*i, not 2*i
                isComposite[j] = true;
        }
    }
    // primes: all i where !isComposite[i]
    return isComposite;
}
""".strip("\n"),
        styles,
    ))
    story.append(diagram_block(
        """
Start from i*i: smaller multiples (2i, 3i, ...) already marked by smaller primes.
Complexity: O(n log log n)  ≈ near-linear
vs checking each number with isPrime: O(n √n) — much worse
""".strip("\n"),
        styles,
    ))

    # ===== 6 FACTORIZATION =====
    story.append(PageBreak())
    story.append(P("6. Prime Factorization", styles["h1"]))
    story.append(code_block(
        """
vector<int> primeFactors(int n) {
    vector<int> factors;
    for (int i = 2; (long long)i * i <= n; i++) {
        while (n % i == 0) {
            factors.push_back(i);
            n /= i;
        }
    }
    if (n > 1) factors.push_back(n); // leftover prime
    return factors;
}
""".strip("\n"),
        styles,
    ))
    story.append(
        P("Complexity O(√n) — same √n bound as prime checking.", styles["body"])
    )

    # ===== 7 MOD =====
    story.append(P("7. Modular Arithmetic &amp; Fast Power", styles["h1"]))
    story.append(
        P(
            "Shows up constantly in “answer mod 10^9+7” problems.",
            styles["body"],
        )
    )
    story.append(code_block(
        """
const long long MOD = 1e9 + 7;

long long add(long long a, long long b) {
    return ((a % MOD) + (b % MOD)) % MOD;
}
long long sub(long long a, long long b) {
    return ((a % MOD) - (b % MOD) + MOD) % MOD; // +MOD avoids negative in C++
}
long long mul(long long a, long long b) {
    return ((a % MOD) * (b % MOD)) % MOD;
}

// Modular exponentiation — O(log exp)
long long power(long long base, long long exp, long long mod) {
    long long result = 1;
    base %= mod;
    while (exp > 0) {
        if (exp & 1) result = result * base % mod;
        base = base * base % mod;
        exp >>= 1;
    }
    return result;
}
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "In C++, (a-b)%MOD can be negative — add MOD before final %. Binary exponentiation: "
        "square the base, multiply into result on odd exponents → O(log exp), same idea as "
        "fast matrix exponentiation for Fibonacci-style DP.",
        styles,
    ))
    story.append(P("Non-modular fast power", styles["caption"]))
    story.append(code_block(
        """
long long power(long long base, long long exp) {
    long long result = 1;
    while (exp > 0) {
        if (exp & 1) result *= base;
        base *= base;
        exp >>= 1;
    }
    return result;
}
""".strip("\n"),
        styles,
    ))

    # ===== 8 BITS =====
    story.append(P("8. Bit Manipulation Basics", styles["h1"]))
    story.append(code_block(
        """
n & 1                 // odd (1) / even (0)
n & (n - 1)           // clear lowest set bit
n & (-n)              // isolate lowest set bit
__builtin_popcount(n) // count set bits (GCC)
n << 1                // *2
n >> 1                // /2
n ^ n == 0            // XOR with self = 0 (single-number problems)

bool isPowerOfTwo(int n) {
    return n > 0 && (n & (n - 1)) == 0;
}
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "Powers of two have exactly one set bit. Clearing that bit with n&amp;(n-1) yields 0.",
        styles,
    ))

    # ===== 9 COMBINATORICS =====
    story.append(PageBreak())
    story.append(P("9. Combinatorics — Factorial &amp; nCr", styles["h1"]))
    story.append(code_block(
        """
long long factorial(int n) {
    long long result = 1;
    for (int i = 2; i <= n; i++) result *= i;
    return result;
}

// nCr under prime MOD — division via modular inverse (Fermat)
long long nCr(int n, int r, long long mod) {
    if (r > n) return 0;
    long long num = 1, den = 1;
    for (int i = 0; i < r; i++) {
        num = num * (n - i) % mod;
        den = den * (i + 1) % mod;
    }
    return num * power(den, mod - 2, mod) % mod;
}
""".strip("\n"),
        styles,
    ))
    story.append(intuition(
        "Fermat’s little theorem (mod prime): a^(mod-2) ≡ a^(-1) (mod p). That’s why "
        "power(den, mod-2, mod) replaces division under modulus.",
        styles,
    ))

    # ===== 10 OVERFLOW =====
    story.append(P("10. Overflow Awareness", styles["h1"]))
    story.append(code_block(
        """
int a = 1e9, b = 1e9;
long long product = (long long)a * b;  // cast BEFORE multiply, not after
""".strip("\n"),
        styles,
    ))
    story.append(recite(
        "Whenever two large ints multiply, cast to long long before the multiplication. "
        "Each may fit in int while the product does not — a cheap way to look careful and "
        "avoid silent wrong answers.",
        styles,
    ))

    # ===== 11 TABLE =====
    story.append(P("11. Quick Reference Table &amp; Recite Bank", styles["h1"]))
    story.append(
        make_table(
            ["Concept", "Formula / Pattern", "Complexity"],
            [
                ["GCD", "gcd(a,b)=gcd(b,a%b)", "O(log min(a,b))"],
                ["LCM", "(a/gcd)*b  (divide first)", "O(log min(a,b))"],
                ["Prime check", "loop to √n", "O(√n)"],
                ["Sieve ≤ n", "mark from i*i", "O(n log log n)"],
                ["Factorization", "divide out primes to √n", "O(√n)"],
                ["Fast power", "binary exponentiation", "O(log exp)"],
                ["Power of 2", "n&gt;0 &amp;&amp; (n&amp;(n-1))==0", "O(1)"],
                ["Popcount", "__builtin_popcount", "O(1) hw"],
                ["Mod sub", "(a-b+MOD)%MOD", "O(1)"],
                ["nCr mod p", "Fermat inverse den^(p-2)", "O(r log p)"],
            ],
            styles,
            col_widths=[1.5 * inch, 2.8 * inch, 2.0 * inch],
        )
    )
    story.append(Spacer(1, 8))
    story.append(recite(
        "Memorize Euclidean GCD, LCM via divide-first, √n prime checks, sieve from i*i, "
        "binary exponentiation, (a-b+MOD)%MOD, and cast-before-multiply. These are the "
        "building blocks that show up inside larger DSA problems.",
        styles,
    ))
    story.append(
        P(
            "End of DSA Maths Basics — rewrite GCD/sieve/modpow from memory before interviews.",
            styles["body"],
        )
    )

    header = make_header_footer(
        "DSA Maths Basics Revision Notes",
        "SDE Interview Prep  |  GCD  |  Primes  |  Modular  |  Bits",
    )
    doc.build(story, onFirstPage=header, onLaterPages=header)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
