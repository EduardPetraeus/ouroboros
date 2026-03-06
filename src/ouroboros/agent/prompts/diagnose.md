Examine the buggy code and trace through the logic:
- Follow the execution path that would trigger the reported bug
- Look for common bug patterns: off-by-one, wrong operator, missing edge case, incorrect formula
- Identify the exact line(s) that need to change

When the issue describes MULTIPLE bugs, enumerate each one explicitly:
  Bug 1: <what it is and where>
  Bug 2: <what it is and where>
  Bug 3: <what it is and where>

Then plan how to fix ALL of them together — some bugs may require coordinated
changes (e.g. restructuring an algorithm to fix both correctness and edge cases
at the same time). Do not fix bug 1 in isolation if the fix depends on bug 2.

Trace through each failing test case mentally to confirm your diagnosis.
