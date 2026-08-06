#!/usr/bin/env python3
"""Generate Binary Search DSA revision PDF."""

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
    out = Path("/workspace/notes/DSA_Binary_Search_Revision_Notes.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="DSA Binary Search Revision Notes",
        author="Interview Prep 2026",
    )

    story = []
    cover(
        story,
        styles,
        "DSA BINARY SEARCH<br/>REVISION NOTES",
        "Problem statements · Intuition · Diagrams · C++ code",
        "Classic BS | Rotated Array | First/Last | Binary Search on Answer",
        "Interview-focused revision of binary search patterns from practice problems.",
    )
    story.append(PageBreak())

    # TOC
    story.append(P("Table of Contents", styles["h1"]))
    for t in [
        "1. Binary Search — Core Explanation",
        "2. Interview Tips &amp; Templates",
        "3. Search in Rotated Sorted Array",
        "4. Find Minimum in Rotated Sorted Array",
        "5. Find First and Last Position of Element",
        "6. Koko Eating Bananas (Binary Search on Answer)",
        "7. Pattern Cheat Sheet &amp; Recite Bank",
    ]:
        story.append(P(t, styles["toc"]))
    story.append(PageBreak())

    # ========== 1 CORE ==========
    story.append(P("1. Binary Search — Core Explanation", styles["h1"]))
    story.append(
        P(
            "Binary search finds a target (or a boundary / answer) by repeatedly cutting a "
            "<b>sorted or monotonic</b> search space in half. Each step discards half the candidates → "
            "<b>O(log n)</b> time.",
            styles["body"],
        )
    )
    story.append(intuition(
        "If the array (or answer space) is sorted/monotonic, asking a question at the middle tells you "
        "which half can still contain the answer — throw the other half away.",
        styles,
    ))
    story.append(diagram_block(
        """
Sorted array:  [1, 3, 5, 7, 9, 11, 13]   target = 9

low=0              mid=3              high=6
                   nums[3]=7 < 9  → discard left (including mid)
                         low=4     mid=5     high=6
                                   nums[5]=11 > 9 → discard right
                         low=4 mid=4 high=4
                                   nums[4]=9 → FOUND
""".strip("\n"),
        styles,
    ))
    story.append(P("Classic template (exact match)", styles["caption"]))
    story.append(code_block(
        """
int binarySearch(vector<int>& a, int target) {
    int low = 0, high = (int)a.size() - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;   // avoids overflow
        if (a[mid] == target) return mid;
        if (a[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1; // not found
}
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["Property", "Detail"],
            [
                ["Prerequisite", "Sorted array OR monotonic answer function"],
                ["Time", "O(log n) comparisons"],
                ["Space", "O(1) iterative; O(log n) recursive stack"],
                ["Mid formula", "low + (high-low)/2 — safer than (low+high)/2"],
                ["Loop variants", "low &lt;= high (exact); low &lt; high (bound/min)"],
            ],
            styles,
            col_widths=[1.4 * inch, 4.9 * inch],
        )
    )

    # ========== 2 TIPS ==========
    story.append(PageBreak())
    story.append(P("2. Interview Tips &amp; Templates", styles["h1"]))
    story.append(P("When to use binary search", styles["h2"]))
    story.append(
        P(
            "• Array is sorted (ascending/descending)<br/>"
            "• Rotated sorted array (still has sorted halves)<br/>"
            "• Need first/last occurrence, lower/upper bound<br/>"
            "• Answer space is monotonic: “if mid works, larger also works” "
            "(minimize) or opposite (maximize) — <b>binary search on answer</b>",
            styles["body"],
        )
    )
    story.append(P("Common interview tips", styles["h2"]))
    story.append(
        make_table(
            ["Tip", "Why it matters"],
            [
                ["State invariant out loud", "“After each step, answer is still in [low, high]”"],
                ["Draw one example mid step", "Shows you understand discard logic"],
                ["Watch duplicates", "May need biased search (first/last) or careful equals"],
                ["Overflow-safe mid", "Use low + (high-low)/2"],
                ["long long for sums/hours", "Feasibility checks can overflow int"],
                ["Don’t confuse index BS vs answer BS", "Koko searches speeds, not pile indices"],
                ["Off-by-one discipline", "Decide mid+1 vs mid carefully; test n=1, empty"],
                ["Name the pattern", "Rotated / bound / BS-on-answer — interviewers love this"],
            ],
            styles,
            col_widths=[2.2 * inch, 4.1 * inch],
        )
    )
    story.append(Spacer(1, 6))
    story.append(P("Two loop styles", styles["caption"]))
    story.append(code_block(
        """
// A) Exact find — include equals, return inside
while (low <= high) { ... if (a[mid]==t) return mid; ... }

// B) Bound / minimize answer — shrink until one candidate left
while (low < high) {
    int mid = low + (high - low) / 2;
    if (feasible(mid)) high = mid;      // keep mid
    else low = mid + 1;
}
return low; // or a[low]
""".strip("\n"),
        styles,
    ))
    story.append(P("Decision cheat", styles["caption"]))
    story.append(diagram_block(
        """
Need index of value in sorted array?          → classic / first-last BS
Array rotated but was sorted?                 → identify sorted half
Need minimum feasible k (speed, capacity)?    → BS on answer + feasibility fn
""".strip("\n"),
        styles,
    ))

    # ========== 3 ROTATED SEARCH ==========
    story.append(PageBreak())
    story.append(P("3. Search in Rotated Sorted Array", styles["h1"]))
    story.append(P("<b>Problem (LC 33)</b>", styles["h2"]))
    story.append(
        P(
            "You are given an integer array <font face='Courier'>nums</font> sorted in ascending order "
            "and rotated at an unknown pivot. Search for <font face='Courier'>target</font> and return "
            "its index, or <font face='Courier'>-1</font> if not present. Must run in <b>O(log n)</b>. "
            "Assume no duplicates.",
            styles["body"],
        )
    )
    story.append(P("Example: <font face='Courier'>nums = [4,5,6,7,0,1,2], target = 0 → 4</font>", styles["body"]))
    story.append(intuition(
        "At any mid, at least one half of [low..high] is sorted. Identify the sorted half; "
        "if target lies in that half’s value range, search there — otherwise search the other half.",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
nums: [4, 5, 6, 7, 0, 1, 2]   target = 0
       low        mid        high

nums[mid]=7 >= nums[low]=4  → LEFT half sorted [4..7]
Is target in [4, 7)?  0 is NOT → discard left → low = mid+1

now: [0, 1, 2]
      low mid high
nums[mid]=1 >= nums[low]=0 → left sorted
target 0 in [0, 1)? YES → high = mid-1 → found at index of 0
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    int search(vector<int>& nums, int target) {
        int n = nums.size();
        int low = 0, high = n - 1;
        while (low <= high) {
            int m = low + (high - low) / 2;
            if (nums[m] == target) return m;

            if (nums[m] >= nums[low]) { // left half sorted
                if (target >= nums[low] && target < nums[m]) high = m - 1;
                else low = m + 1;
            } else { // right half sorted
                if (target > nums[m] && target <= nums[high]) low = m + 1;
                else high = m - 1;
            }
        }
        return -1;
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["Complexity", "Value"],
            [["Time", "O(log n)"], ["Space", "O(1)"]],
            styles,
            col_widths=[1.5 * inch, 4.8 * inch],
        )
    )

    # ========== 4 FIND MIN ==========
    story.append(PageBreak())
    story.append(P("4. Find Minimum in Rotated Sorted Array", styles["h1"]))
    story.append(P("<b>Problem (LC 153)</b>", styles["h2"]))
    story.append(
        P(
            "Given a rotated sorted array of unique elements, return the <b>minimum</b> element. "
            "Must be <b>O(log n)</b>.",
            styles["body"],
        )
    )
    story.append(P("Example: <font face='Courier'>[4,5,6,7,0,1,2] → 0</font>", styles["body"]))
    story.append(intuition(
        "The minimum is the rotation pivot. If the current window is already sorted "
        "(nums[start] &lt; nums[end]), the min is nums[start]. Otherwise, if mid is in the sorted "
        "left half, the pivot is to the right of mid; else the pivot is at mid or to its left.",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
[4, 5, 6, 7, 0, 1, 2]
 s           m        e
 nums[s]=4 >? still rotated (4 !< 2 is false for s<e check: 4 < 2? NO)
 nums[m]=7 >= nums[s]=4 → left sorted → min on RIGHT → start = m+1

[0, 1, 2]
 s  m  e
 nums[s]=0 < nums[e]=2 → window sorted → break → answer nums[start]=0

Important: use end = mid (not mid-1) when going left — mid may BE the minimum.
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    int findMin(vector<int>& num) {
        int start = 0, end = (int)num.size() - 1;

        while (start < end) {
            if (num[start] < num[end])
                break; // already sorted in this window

            int mid = (start + end) / 2;

            if (num[mid] >= num[start])
                start = mid + 1; // min in right half
            else
                end = mid;       // min at mid or left
        }
        return num[start];
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        P(
            "<b>Follow-up:</b> with duplicates (LC 154), when values equal you may need "
            "<font face='Courier'>start++</font> — worst case O(n).",
            styles["body"],
        )
    )

    # ========== 5 FIRST LAST ==========
    story.append(PageBreak())
    story.append(P("5. Find First and Last Position of Element", styles["h1"]))
    story.append(P("<b>Problem (LC 34)</b>", styles["h2"]))
    story.append(
        P(
            "Given a sorted array that may contain duplicates, find the starting and ending positions "
            "of a given <font face='Courier'>target</font>. Return "
            "<font face='Courier'>[-1, -1]</font> if not found. Algorithm must be <b>O(log n)</b>.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Example: <font face='Courier'>nums = [5,7,7,8,8,10], target = 8 → [3,4]</font>",
            styles["body"],
        )
    )
    story.append(intuition(
        "One exact binary search finds “any” hit. With duplicates you need two biased searches: "
        "for the first index, on match keep going left; for the last index, on match keep going right.",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
[5, 7, 7, 8, 8, 10]  target = 8

LEFTMOST search (bias left on match):
  when nums[m] >= target: if equal save low=m; always j = m-1
  continues left until first 8 at index 3

RIGHTMOST search (bias right on match):
  when nums[m] <= target: if equal save high=m; always i = m+1
  continues right until last 8 at index 4

Result: {3, 4}
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    vector<int> searchRange(vector<int>& nums, int target) {
        int n = nums.size();
        int i = 0, j = n - 1;
        int low = -1;

        // leftmost
        while (i <= j) {
            int m = i + (j - i) / 2;
            if (nums[m] >= target) {
                if (nums[m] == target) low = m;
                j = m - 1;
            } else i = m + 1;
        }
        if (low == -1) return {-1, -1};

        i = 0; j = n - 1;
        int high = -1;

        // rightmost
        while (i <= j) {
            int m = i + (j - i) / 2;
            if (nums[m] <= target) {
                if (nums[m] == target) high = m;
                i = m + 1;
            } else j = m - 1;
        }
        return {low, high};
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["Complexity", "Value"],
            [["Time", "O(log n) — two binary searches"], ["Space", "O(1)"]],
            styles,
            col_widths=[1.5 * inch, 4.8 * inch],
        )
    )

    # ========== 6 KOKO ==========
    story.append(PageBreak())
    story.append(P("6. Koko Eating Bananas (Binary Search on Answer)", styles["h1"]))
    story.append(P("<b>Problem (LC 875)</b>", styles["h2"]))
    story.append(
        P(
            "Koko has <font face='Courier'>piles[i]</font> bananas in each pile. With speed "
            "<font face='Courier'>k</font> bananas/hour she chooses one pile per hour and eats "
            "<font face='Courier'>min(k, pile)</font> (effectively "
            "<font face='Courier'>ceil(pile/k)</font> hours per pile). She must finish within "
            "<font face='Courier'>h</font> hours. Return the <b>minimum</b> integer speed "
            "<font face='Courier'>k</font>.",
            styles["body"],
        )
    )
    story.append(
        P(
            "Example: <font face='Courier'>piles = [3,6,7,11], h = 8 → 4</font>",
            styles["body"],
        )
    )
    story.append(intuition(
        "You are not searching indices in piles — you search the speed itself. Speeds are monotonic: "
        "if speed m finishes in time, any faster speed also works, so you can try slower to minimize. "
        "Search range is [1, max(piles)].",
        styles,
    ))
    story.append(P("Logic diagram", styles["caption"]))
    story.append(diagram_block(
        """
Answer space (speed k):  1 -------- m -------- max(piles)

feasibility(m):
  hours = sum over piles of ceil(pile / m)
  if hours <= h  → m is feasible → record ans=m, try smaller (high = m-1)
  else           → too slow      → need larger k (low = m+1)

Example piles=[3,6,7,11], h=8
  k=4: ceil(3/4)+ceil(6/4)+ceil(7/4)+ceil(11/4) = 1+2+2+3 = 8 ≤ 8 ✓
  try smaller... minimum feasible k = 4
""".strip("\n"),
        styles,
    ))
    story.append(P("C++ code", styles["caption"]))
    story.append(code_block(
        """
class Solution {
public:
    int minEatingSpeed(vector<int>& piles, int ha) {
        int maxP = *max_element(piles.begin(), piles.end());
        int n = piles.size(), ans = INT_MAX, l = 1, h = maxP;

        while (l <= h) {
            int m = l + (h - l) / 2;
            long long hours = 0;
            for (int i = 0; i < n; i++)
                hours += (piles[i] % m == 0) ? piles[i] / m : piles[i] / m + 1;
                // equivalent: (piles[i] + m - 1LL) / m

            if (hours <= ha) {
                ans = m;      // feasible — try slower
                h = m - 1;
            } else {
                l = m + 1;    // too slow
            }
        }
        return ans;
    }
};
""".strip("\n"),
        styles,
    ))
    story.append(
        make_table(
            ["Complexity", "Value"],
            [
                ["Time", "O(n log M), M = max(piles)"],
                ["Space", "O(1)"],
                ["Key tip", "Use long long for hours sum"],
            ],
            styles,
            col_widths=[1.5 * inch, 4.8 * inch],
        )
    )

    # ========== 7 CHEAT SHEET ==========
    story.append(PageBreak())
    story.append(P("7. Pattern Cheat Sheet &amp; Recite Bank", styles["h1"]))
    story.append(
        make_table(
            ["Problem", "Pattern", "Key idea"],
            [
                ["Rotated search", "Sorted-half discard", "One half always sorted; range-check target"],
                ["Rotated find min", "Pivot hunt", "Min is pivot; end=mid when going left"],
                ["First / last position", "Biased BS ×2", "On match go left for first, right for last"],
                ["Koko bananas", "BS on answer", "Minimize k with hours(k) ≤ h feasibility"],
            ],
            styles,
            col_widths=[1.7 * inch, 1.5 * inch, 3.1 * inch],
        )
    )
    story.append(Spacer(1, 8))
    story.append(recite(
        "Binary search halves a monotonic search space each step. Always say the invariant, use "
        "overflow-safe mid, and identify whether you search indices or the answer value.",
        styles,
    ))
    story.append(recite(
        "Rotated array: identify the sorted half and discard the impossible side. "
        "First/last: two biased searches. Koko: binary search speed in [1, max] using ceil-hour checks.",
        styles,
    ))
    story.append(
        P(
            "End of Binary Search revision notes — redraw one diagram per problem from memory, "
            "then recode without looking.",
            styles["body"],
        )
    )

    header = make_header_footer(
        "DSA Binary Search Revision Notes",
        "SDE Interview Prep  |  Binary Search  |  Patterns  |  C++",
    )
    doc.build(story, onFirstPage=header, onLaterPages=header)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build()
