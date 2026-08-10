# Editor Three-Column Layout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the Instagram preview out of the right settings panel into a dedicated middle column while preserving card editing, text controls, live synchronization, and PNG export.

**Architecture:** Keep `state.cards` as the single source of truth. Restructure the editor shell into `#workspace` with `#preview`, `#cards`, and `#panel` siblings; move only the existing `#pPhone` markup into `#preview`. Use CSS Grid for desktop and a single-column media query for narrow screens. Reuse `updatePhone()`, `showPanel()`, and existing event handlers rather than introducing a second preview state.

**Tech Stack:** Self-contained HTML/CSS/JavaScript template, Python `build_editor.py`, static verification with Python `unittest` and browser smoke checks.

## Global Constraints

- Keep the editor self-contained: no server, external runtime, or new dependency.
- Preserve the existing `state.cards` / card `_ov` JSON shape and localStorage key.
- Preserve existing direct card editing, right-panel text controls, image replacement, card ordering, duplication/deletion, and PNG export.
- Desktop order must be `#preview → #cards → #panel`.
- Narrow screens must stack `#preview → #cards → #panel` without horizontal overflow.
- The Instagram preview remains read-only and is updated by cloning the selected card.

---

### Task 1: Add static layout regression tests

**Files:**
- Create: `tests/test_editor_three_column_layout.py`
- Read: `editor/template.html`
- Read: `docs/superpowers/specs/2026-08-03-editor-three-column-layout-design.md`

**Interfaces:**
- Consumes: template source text from `editor/template.html`.
- Produces: deterministic checks for the shell order, preview ownership, and responsive rules used by later tasks.

- [ ] **Step 1: Write failing tests for the intended shell**

```python
from pathlib import Path
import unittest


TEMPLATE = Path(__file__).parents[1] / "editor" / "template.html"


class EditorThreeColumnLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = TEMPLATE.read_text(encoding="utf-8")

    def test_workspace_contains_columns_in_requested_order(self):
        self.assertLess(self.html.index('id="preview"'), self.html.index('id="cards"'))
        self.assertLess(self.html.index('id="preview"'), self.html.index('id="panel"'))

    def test_preview_is_not_nested_in_settings_panel(self):
        preview = self.html.index('id="preview"')
        panel = self.html.index('id="panel"')
        self.assertLess(preview, panel)
        self.assertNotIn('id="pPhone"', self.html[panel:])

    def test_responsive_layout_rule_exists(self):
        self.assertIn("#workspace", self.html)
        self.assertIn("@media", self.html)
        self.assertIn("grid-template-columns: 1fr", self.html)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the new tests to confirm the pre-change template fails**

Run: `python3 -m unittest tests/test_editor_three_column_layout.py -v`

Expected: FAIL because `#preview` does not exist yet and `#pPhone` is still inside `#panel`.

- [ ] **Step 3: Commit the regression tests**

```bash
git add tests/test_editor_three_column_layout.py
git commit -m "test: define editor three-column layout contract"
```

### Task 2: Restructure the editor shell and CSS layout

**Files:**
- Modify: `editor/template.html` (layout CSS near `#cards`/`#panel`, shell markup around `#cards`, `#pPhone`, and `#panel`)

**Interfaces:**
- Consumes: the failing layout contract from Task 1.
- Produces: sibling DOM regions `#preview`, `#cards`, and `#panel` in the required order.

- [ ] **Step 1: Add the workspace grid and preview column styles**

Add a wrapper around the three regions and use the existing panel width. The desktop rules should follow this shape:

```css
#workspace {
  display: grid;
  grid-template-columns: minmax(420px, 1fr) minmax(0, 1fr) 340px;
  min-height: calc(100vh - 64px);
}
#cards {
  min-width: 0;
  padding: 130px 40px 120px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 36px;
}
#preview {
  min-width: 0;
  padding: 88px 18px 40px;
  display: flex;
  justify-content: flex-start;
  align-items: center;
  flex-direction: column;
}
#preview .grp { width: 100%; }
#preview .phone { position: sticky; top: 88px; }
#preview { border-right: 1px solid #3D4048; }
#panel {
  position: sticky;
  top: 64px;
  height: calc(100vh - 64px);
  width: auto;
  min-width: 0;
  overflow-y: auto;
}
```

Remove the old `#cards` right padding reserved for the fixed panel and replace fixed right positioning on `#panel` with its grid-column placement.

- [ ] **Step 2: Move the preview markup into the middle region**

Place the existing `#pPhone` block inside:

```html
<main id="workspace">
  <div id="cards"></div>
  <section id="preview" aria-label="인스타그램 미리보기">
    <!-- existing #pPhone block -->
  </section>
  <aside id="panel" aria-label="텍스트 및 스타일 수정 패널">
    <!-- existing settings groups, excluding #pPhone -->
  </aside>
</main>
```

Keep the `#wire` overlay outside `#workspace` so its absolute positioning continues to reference the document viewport.

- [ ] **Step 3: Add the narrow-screen stacking rule**

Add a dedicated `max-width: 1100px` rule after the desktop layout rules:

```css
@media (max-width: 1100px) {
  #workspace { display: block; }
  #cards { padding: 108px 20px 60px; }
  #preview { padding: 24px 20px 40px; }
  #preview .phone { position: static; }
  #panel {
    position: static;
    height: auto;
    max-height: none;
    border-left: 0;
    border-top: 1px solid #2E3138;
  }
}
```

- [ ] **Step 4: Run the static layout tests**

Run: `python3 -m unittest tests/test_editor_three_column_layout.py -v`

Expected: PASS for shell order, preview ownership, and responsive rules.

- [ ] **Step 5: Commit the shell/layout change**

```bash
git add editor/template.html
git commit -m "feat: separate editor preview into three-column layout"
```

### Task 3: Preserve preview and panel synchronization

**Files:**
- Modify: `editor/template.html` (preview initialization and event wiring around `updatePhone()`, `renderAll()`, and selection handlers)
- Modify: `tests/test_editor_three_column_layout.py`

**Interfaces:**
- Consumes: sibling `#preview` DOM and existing `state.cards` render path from Task 2.
- Produces: unchanged `updatePhone()` behavior with the preview in its new owner region.

- [ ] **Step 1: Add source-level synchronization assertions**

Extend the test file with checks that the template still contains the existing preview selectors and selection-to-phone synchronization:

```python
    def test_preview_update_contract_is_preserved(self):
        for selector in (".ph-media", ".ph-name", ".ph-cap-name", ".ph-cap-txt"):
            self.assertIn(selector, self.html)
        self.assertIn("phoneIdx = selCardIdx", self.html)
        self.assertIn("function updatePhone()", self.html)
        self.assertIn("function schedulePhone()", self.html)
```

- [ ] **Step 2: Run the synchronization test before implementation changes**

Run: `python3 -m unittest tests/test_editor_three_column_layout.py -v`

Expected: PASS for the existing selectors and functions.

- [ ] **Step 3: Make only selector-safe JavaScript adjustments**

Keep global selectors (`document.querySelector('.ph-prev')`, `.ph-next`, `.ph-media`, `.ph-name`, `.ph-cap-*`) unchanged because those elements remain unique in `#preview`. If `renderAll()` currently assumes `#panel` contains the phone, remove only that assumption; do not create a second state object or duplicate event handlers. Confirm `phoneIdx = selCardIdx` remains in the card `focusin` path.

Add scroll-to-preview synchronization with a single animation-frame scheduler:

```js
function syncPhoneToScroll() {
  const slots = [...document.querySelectorAll('#cards .slot')];
  // Choose the visible card whose center is nearest the viewport center.
  // Update phoneIdx only when the winning card changes, then call updatePhone().
}
window.addEventListener('scroll', scheduleScrollSync, { passive: true });
```

Keep `#preview` fixed as a whole viewport column (`left: 0; top: 64px; bottom: 0`) and reset it to normal flow in the narrow-screen media query. Assign `#cards` to grid column 2 and `#panel` to grid column 3 so the fixed preview does not collapse the remaining columns.

- [ ] **Step 4: Run the synchronization tests**

Run: `python3 -m unittest tests/test_editor_three_column_layout.py -v`

Expected: PASS with the preview markup outside `#panel`.

- [ ] **Step 5: Commit the synchronization-preservation change**

```bash
git add editor/template.html tests/test_editor_three_column_layout.py
git commit -m "test: preserve preview synchronization after layout split"
```

### Task 4: Build and run browser-level smoke verification

**Files:**
- Read: `build_editor.py`
- Read: `sample_clean.json`
- Generate temporarily: `/tmp/cardnews-three-column-editor.html`

**Interfaces:**
- Consumes: the updated template and existing builder.
- Produces: a verified self-contained editor artifact; no source changes expected unless a smoke check finds a regression.

- [ ] **Step 1: Build a representative editor artifact**

Run: `python3 build_editor.py --input sample_clean.json --output /tmp/cardnews-three-column-editor.html`

Expected: build succeeds and reports an HTML file with embedded fonts/images.

- [ ] **Step 2: Verify the generated artifact contains the three regions**

Run:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('/tmp/cardnews-three-column-editor.html')
s = p.read_text(encoding='utf-8')
assert s.index('id="preview"') < s.index('id="cards"') < s.index('id="panel"')
assert 'id="pPhone"' in s
assert 'grid-template-columns: minmax(420px, 1fr) minmax(0, 1fr) 340px' in s
print('generated layout contract: PASS')
PY
```

- [ ] **Step 3: Run browser smoke checks**

Open the artifact with `open /tmp/cardnews-three-column-editor.html` and verify:

1. Desktop shows cards on the left, phone preview in the middle, and settings panel on the right.
2. Focusing a headline updates the middle phone card and opens the right panel controls.
3. Editing the headline, moving the phone card, and changing a font slider update the left card and middle preview together.
4. Previous/next phone buttons change only the preview card and counter.
5. A PNG download contains only the card, without phone chrome or settings UI.
6. Resizing below 1100px stacks the three regions in left-to-right source order without horizontal overflow.

- [ ] **Step 4: Remove the temporary artifact after verification**

Run: `/usr/bin/trash /tmp/cardnews-three-column-editor.html`

- [ ] **Step 5: Complete verification and leave no temporary files**

```bash
git status --short
git diff --check
```

Expected: no temporary editor artifact remains and `git diff --check` reports no whitespace errors. If the smoke check required a source fix, commit that fix separately with a message describing the observed regression.
