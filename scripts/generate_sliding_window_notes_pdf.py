#!/usr/bin/env python3
"""Generate Two Pointers / Sliding Window DSA revision PDF."""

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
    out = Path("/workspace/notes/DSA_Two_Pointers_Sliding_Window_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="DSA Two Pointers / Sliding Window Revision Notes",
        author="Interview Prep 2026",
    )

    story = []
    cover(
        story,
        styles,
        "DSA TWO POINTERS<br/>&amp; SLIDING WINDOW",
        "Problem statements · Intuition · Diagrams · C++ code",
        "Variable window | Fixed window | Unique constraint | Interview tips",
        "Revision notes from practiced sliding-window / two-pointer problems.",
    )
    story.append(PageBreak())

    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "1. Two Pointers &amp; Sliding Window — Core Explanation",
        "2. Interview Tips &amp; Templates",
        "3. Minimum Size Subarray Sum",
        "4. Longest Substring Without Repeating Characters",
        "5. Maximum Sum of Distinct Subarrays With Length K",
        "6. Pattern Cheat Sheet &amp; Recite Bank",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ===== 1 CORE =====
    story.append(P("1. Two Pointers &amp; Sliding Window — Core Explanation", styles["h1"]))
    story.append(
        P(
            "Two pointers maintain indices <font face='Courier'>i</font> (left) and "
            "<font face='Courier'>j</font> (right) that move over an array/string. "
            "A <b>sliding window</b> is the contiguous segment <font face='Courier'>[i..j]</font> "
            "(or <font face='Courier'>[i, j)</font>). Instead of checking every subarray "
            "(O(n²)), you expand/shrink the window in amortized <b>O(n)</b>.",
            styles["body"],
        )
    )
    story.append(intuition(
        "If adding the right element only makes the window “more extreme” in one direction "
        "(sum grows with positives, uniqueness breaks only when a duplicate enters), you can "
        "move pointers monotonically — each index is processed a constant number of times.",
        styles,
    ))
    story.append(diagram_block(
        """
Array:  [ a0 | a1 | a2 | a3 | a4 | a5 ]
                 i ---------- j
                 <--- window --->

Expand j (include new element) when you need a larger / more complete window
Shrink i (remove left)         when window becomes invalid or too big
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["Variant", "Meaning", "Typical goal"],
            [
                ["Variable window", "Length changes", "Min length valid / max length valid"],
                ["Fixed window", "Length always k", "Best score among all size-k windows"],
                ["Two pointers (not window)", "Meet in middle / opposite ends", "Pair sum, palindrome, partition"],
            ],
            styles,
            col_widths=[1.6 * inch, 2.0 * inch, 2.7 * inch],
        )
    )
    story.append(Spacer(1, 5))
    story.append(
        P(
            "<b>Prerequisite for classic sum windows:</b> usually non-negative numbers "
            "(monotonic sum). With negatives, plain shrink-on-sum-too-big logic can fail.",
            styles["body"],
        )
    )

    # ===== 2 TIPS =====
    story.append(P("2. Interview Tips &amp; Templates", styles["h1"]))
    story.append(
        make_table(
            ["Tip", "Why"],
            [
                ["Say the invariant", "“Window [i..j] always satisfies property P”"],
                ["Each index moves ≤ once", "Argue O(n) clearly to interviewer"],
                ["Decide [i,j] vs [i,j)", "Avoid off-by-one on length = j-i or j-i+1"],
                ["Shrink in a while, not if", "May need multiple removals after one expand"],
                ["Track extras in map/set", "Counts, last index, uniqueness"],
                ["Use long long for sums", "Prevent overflow"],
                ["Name fixed vs variable", "Shows pattern recognition"],
                ["Test edge cases", "Empty, k&gt;n, all duplicates, single element"],
            ],
            styles,
            col_widths=[2.0 * inch, 4.3 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(P("Variable-window template", styles["caption"]))
    story.append(code_block(
        """
int i = 0;
for (int j = 0; j < n; j++) {
    // 1) add nums[j] into window state (sum / map / set)
    // 2) while window INVALID: remove nums[i], i++
    // 3) update answer using current valid window
}
""".strip("\n"),
        styles,
    ))
    story.append(P("Fixed-window template (size k)", styles["caption"]))
    story.append(code_block(
        """
// maintain window length <= k; score only when length == k
while (j < n) {
    add(nums[j]);
    while (invalid_or_too_long) { remove(nums[i]); i++; }
    if (j - i + 1 == k) ans = best(ans, score);
    j++;
}
""".strip("\n"),
        styles,
    ))
    story.append(diagram_block(
        """
Need shortest subarray with sum >= target?     → variable, minimize length
Need longest substring with unique chars?      → variable, maximize length
Need best score among size-k distinct windows? → fixed k + uniqueness set
""".strip("\n"),
        styles,
    ))

    # ===== 3 MIN SUBARRAY =====
    story.append(PageBreak())
    story.append(P("3. Minimum Size Subarray Sum", styles["h1"]))
    story.append(P("<b>Problem (LC 209)</b>", styles["h2"]))
    story.append(
        P(
            "Given a positive integer array <font face='Courier'>nums</font> and an integer "
            "<font face='Courier'>target</font>, return the <b>minimal length</b> of a contiguous "
            "subarray whose sum is <b>≥ target</b>. If no such subarray exists, return "
            "<font face='Courier'>0</font>.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Example: <font face='Courier'>target = 7, nums = [2,3,1,2,4,3] → 2</font> "
            "(subarray <font face='Courier'>[4,3]</font>).",
            styles["body"],
        )
    )
    story.append(intuition(
        "All numbers are positive, so expanding right only increases sum, shrinking left only "
        "decreases sum. Grow j until sum ≥ target, then shrink i as far as possible while still "
        "valid, tracking the minimum window length.",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
nums: [2, 3, 1, 2, 4, 3]   target = 7

j advances, sum grows:
[2,3,1,2] sum=8 >= 7 → length=4, shrink from left...
 after shrinks, later window [4,3] sum=7 → length=2  (best)

Pointers only move forward → O(n)
Window represented as [i, j) after j++  → length = j - i
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    int minSubArrayLen(int target, vector<int>& nums) {
        int n = nums.size();
        int i = 0, j = 0, ans = INT_MAX, sum = 0;

        while (j < n) {
            sum += nums[j];
            j++;
            while (sum >= target) {
                ans = min(ans, j - i); // window [i, j)
                sum -= nums[i];
                i++;
            }
        }
        return ans == INT_MAX ? 0 : ans;
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["", "Detail"],
            [
                ["Pattern", "Variable window — minimize length"],
                ["Time / Space", "O(n) / O(1)"],
                ["Trap", "Negatives break this approach"],
            ],
            styles,
            col_widths=[1.4 * inch, 4.9 * inch],
        )
    )

    # ===== 4 LONGEST UNIQUE =====
    story.append(PageBreak())
    story.append(P("4. Longest Substring Without Repeating Characters", styles["h1"]))
    story.append(P("<b>Problem (LC 3)</b>", styles["h2"]))
    story.append(
        P(
            "Given a string <font face='Courier'>s</font>, find the length of the longest substring "
            "without repeating characters.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Example: <font face='Courier'>s = \"abcabcbb\" → 3</font> "
            "(substring <font face='Courier'>\"abc\"</font>).",
            styles["body"],
        )
    )
    story.append(intuition(
        "Keep window [i..j] with unique characters. Store each character’s last index. "
        "When s[j] already appears inside the current window, jump i to one past that old index "
        "(no need to shrink one-by-one).",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
s: a b c a b c b b
   0 1 2 3 4 5 6 7

j=3, char='a', lastOcc['a']=0, and 0 is still inside [i..j]
→ i = 0+1 = 1   window becomes "bca..."

Always: ans = max(ans, j-i+1); lastOcc[s[j]] = j; j++

Ignore stale lastOcc entries with index < i (outside window)
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    int lengthOfLongestSubstring(string s) {
        int n = s.length();
        unordered_map<char, int> lastOcc;
        int i = 0, j = 0, ans = 0;

        while (j < n) {
            if (lastOcc.contains(s[j]) &&
                lastOcc[s[j]] >= i && lastOcc[s[j]] <= j) {
                i = lastOcc[s[j]] + 1; // jump left past duplicate
            }
            ans = max(ans, j - i + 1);
            lastOcc[s[j]] = j;
            j++;
        }
        return ans;
    }
};
// Note: contains() is C++20; otherwise use lastOcc.count(s[j])
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["", "Detail"],
            [
                ["Pattern", "Variable window — maximize length + uniqueness"],
                ["Time / Space", "O(n) / O(min(n, charset))"],
                ["Alt approach", "unordered_set + shrink i one step while duplicate exists"],
            ],
            styles,
            col_widths=[1.4 * inch, 4.9 * inch],
        )
    )

    # ===== 5 MAX DISTINCT K =====
    story.append(PageBreak())
    story.append(P("5. Maximum Sum of Distinct Subarrays With Length K", styles["h1"]))
    story.append(P("<b>Problem (LC 2461)</b>", styles["h2"]))
    story.append(
        P(
            "You are given an integer array <font face='Courier'>nums</font> and an integer "
            "<font face='Courier'>k</font>. Find the maximum subarray sum of all subarrays of "
            "length <b>exactly k</b> that contain <b>all distinct</b> elements. Return "
            "<font face='Courier'>0</font> if no such subarray exists.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Example: <font face='Courier'>nums = [1,5,4,2,9,9,9], k = 3 → 15</font> "
            "(<font face='Courier'>[4,2,9]</font>).",
            styles["body"],
        )
    )
    story.append(intuition(
        "Two constraints: window length must be exactly k to score, and all elements must be "
        "unique. Expand right; while the new value duplicates something in the window OR length "
        "exceeds k, shrink from the left. When length == k, update the max sum.",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
nums: [1, 5, 4, 2, 9, 9, 9]   k = 3
       i        j

Add nums[j] into sum first.
While nums[j] already in set OR size > k:
    remove nums[i] from sum+set, i++

If size == k: ans = max(ans, sum)
Then insert nums[j] into set, j++

Order matters: shrink BEFORE inserting nums[j] into the set.
Use long long for sum.
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    long long maximumSubarraySum(vector<int>& nums, int k) {
        int n = nums.size();
        long long ans = 0, i = 0, j = 0, sum = 0;
        unordered_set<int> tracker;

        while (j < n) {
            sum += nums[j];
            while (tracker.contains(nums[j]) || j - i + 1 > k) {
                sum -= nums[i];
                tracker.erase(nums[i]);
                i++;
            }
            if (j - i + 1 == k) ans = max(ans, sum);
            tracker.insert(nums[j]);
            j++;
        }
        return ans;
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["", "Detail"],
            [
                ["Pattern", "Fixed window length k + distinct set"],
                ["Time / Space", "O(n) avg / O(k)"],
                ["Key detail", "Check duplicate of nums[j] before inserting it"],
            ],
            styles,
            col_widths=[1.4 * inch, 4.9 * inch],
        )
    )

    # ===== 6 CHEAT =====
    story.append(PageBreak())
    story.append(P("6. Pattern Cheat Sheet &amp; Recite Bank", styles["h1"]))
    story.append(
        make_table(
            ["Problem", "Window", "Goal", "State"],
            [
                ["Min subarray sum ≥ target", "Variable", "Min length", "running sum"],
                ["Longest unique substring", "Variable", "Max length", "lastOcc map"],
                ["Max distinct sum length k", "Fixed k", "Max sum", "sum + unordered_set"],
            ],
            styles,
            col_widths=[2.2 * inch, 1.1 * inch, 1.2 * inch, 1.8 * inch],
        )
    )
    story.append(Spacer(1, 8))
    story.append(P("Quick decision guide", styles["caption"]))
    story.append(diagram_block(
        """
Valid condition on contiguous segment + want min/max length/sum?
  → Sliding window / two pointers

Positive nums + sum threshold?
  → Expand j, shrink i while valid (LC 209 style)

Uniqueness / frequency limits?
  → Maintain set or count map while moving i/j

Exactly size k?
  → Fixed window; only update answer when length == k
""".strip("\n"),
        styles,
    ))
    story.append(recite(
        "Sliding window keeps a contiguous [i..j] and moves pointers forward only. "
        "Argue O(n) because each index enters and leaves at most once. Always state the window "
        "invariant and whether the window is variable or fixed size.",
        styles,
    ))
    story.append(recite(
        "For min length with sum ≥ target, grow until valid then shrink. For longest unique "
        "substring, jump i past the previous occurrence. For distinct size-k max sum, shrink on "
        "duplicate or overflow of k, and score only at length k.",
        styles,
    ))
    story.append(
        P(
            "End of Two Pointers / Sliding Window notes — redraw one diagram per problem, "
            "then recode without looking.",
            styles["body"],
        )
    )

    header = make_header_footer(
        "DSA Two Pointers / Sliding Window Revision Notes",
        "SDE Interview Prep  |  Sliding Window  |  Two Pointers  |  C++",
    )
    doc.build(story, onFirstPage=header, onLaterPages=header)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
