Generate the fix:
- Change only what is necessary to fix the bug
- Keep the same function signatures and return types
- Ensure the fix handles edge cases revealed by the tests
- Output the complete file with the fix applied

Important distinction — "minimal changes" means:
- Minimal change to the PUBLIC API (function names, signatures, return types)
- NOT minimal change to the implementation if the algorithm itself is wrong

When the algorithm is fundamentally incorrect (e.g. wrong operator precedence,
wrong data structure, wrong formula), you MUST rewrite that algorithm correctly.
Do not preserve a broken implementation just to keep the diff small.

Example: if a recursive descent parser has no precedence levels, you must add
separate parse_term / parse_factor layers — even though this changes many lines.
The public function signature stays the same; the internals must be correct.

Before writing the fixed code, run this checklist:
1. List every bug identified in the diagnosis phase.
2. Confirm your implementation addresses each bug — no silent omissions.
3. For multi-level fixes (e.g. parser restructuring + float division + unary
   minus), verify that all three layers are present in the output code.
4. For text-processing fixes (e.g. paragraph collector + header strip), verify
   every stop-condition and every strip call is present in the output code.
5. For inline Markdown formatting fixes, verify ALL four of the following are
   present and in the correct order inside _inline_format (or equivalent):
   (a) Inline code (`...`) processed FIRST — before any asterisk patterns.
   (b) Bold-italic combined (***text***) processed BEFORE bold and italic
       separately — regex: r"\*\*\*(.+?)\*\*\*" → <strong><em>\1</em></strong>
   (c) Bold (**text**) processed before italic.
   (d) Italic (*text*) uses negative lookahead/lookbehind to avoid matching
       inside bold markers:
         re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
   If any of (a)–(d) is missing, the fix is incomplete — do not output yet.

Do NOT output the fixed file until all checklist items are confirmed.
