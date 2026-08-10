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
        preview_region = self.html.index('<section id="preview"')
        preview_end = self.html.index('</section>', preview_region)
        preview = self.html.index('id="preview"')
        panel = self.html.index('id="panel"')
        self.assertLess(preview, panel)
        self.assertGreater(self.html.index('id="pPhone"'), preview_region)
        self.assertLess(self.html.index('id="pPhone"'), preview_end)
        self.assertNotIn('id="pPhone"', self.html[panel:])

    def test_responsive_layout_rule_exists(self):
        self.assertIn("#workspace", self.html)
        self.assertIn("@media", self.html)
        self.assertIn("grid-template-columns: 1fr", self.html)

    def test_editor_and_preview_columns_are_balanced(self):
        self.assertIn(
            "grid-template-columns: minmax(420px, 1fr) minmax(0, 1fr) 340px",
            self.html,
        )
        self.assertIn("border-right: 1px solid #3D4048", self.html)
        self.assertIn("width: min(100%, 380px)", self.html)

    def test_preview_stays_fixed_while_cards_scroll(self):
        self.assertIn("position: fixed;", self.html)
        self.assertIn("width: calc((100vw - 340px) / 2)", self.html)
        self.assertIn("overflow: hidden", self.html)
        self.assertIn("grid-column: 2", self.html)
        self.assertIn("grid-column: 3", self.html)
        self.assertIn("padding: 12px 18px 20px", self.html)
        self.assertIn("function syncPhoneToScroll()", self.html)
        self.assertIn("window.addEventListener('scroll', scheduleScrollSync", self.html)

    def test_preview_update_contract_is_preserved(self):
        for selector in (".ph-media", ".ph-name", ".ph-cap-name", ".ph-cap-txt"):
            self.assertIn(selector, self.html)
        self.assertIn("phoneIdx = selCardIdx", self.html)
        self.assertIn("function updatePhone()", self.html)
        self.assertIn("function schedulePhone()", self.html)

    def test_empty_saved_state_falls_back_to_embedded_cards(self):
        self.assertIn("Array.isArray(saved.cards) && saved.cards.length > 0", self.html)
        self.assertIn("return defaultState();", self.html)

    def test_theme_controls_live_in_right_panel(self):
        toolbar_end = self.html.index('</div>', self.html.index('<div id="toolbar">'))
        panel_start = self.html.index('<aside id="panel"')
        panel_end = self.html.index('</aside>', panel_start)
        self.assertNotIn('class="theme-chip"', self.html[:toolbar_end])
        self.assertIn('id="pTheme"', self.html[panel_start:panel_end])
        self.assertIn('class="theme-chip"', self.html[panel_start:panel_end])
        for color_id in ('id="cBg"', 'id="cAccent"', 'id="cEm"'):
            self.assertIn(color_id, self.html[panel_start:panel_end])

    def test_minimal_family_is_removed_from_editor(self):
        self.assertNotIn('data-fam="minimal"', self.html)
        self.assertNotIn("minimal: { name:", self.html)
        self.assertNotIn("function renderList", self.html)
        self.assertNotIn("function renderEditorial", self.html)

    def test_clean_family_is_labeled_information(self):
        self.assertIn('data-fam="clean"', self.html)
        self.assertIn('>2 정보성</button>', self.html)
        self.assertIn("clean: { name: '정보성'", self.html)

    def test_partial_text_color_markup_and_toggle_hooks_exist(self):
        self.assertIn('class="tx-color"', self.html)
        self.assertIn('{color:' , self.html)
        self.assertIn("function unwrapSelection", self.html)
        self.assertIn("wrapSelection('tx-color'", self.html)
        self.assertIn("matchingAncestor", self.html)

    def test_center_guides_and_image_scale_are_supported(self):
        self.assertIn('id="guides"', self.html)
        self.assertIn('function positionGuides()', self.html)
        self.assertIn('guidesActive = true', self.html)
        self.assertIn('o.zm = +(startZm * ratio)', self.html)
        self.assertIn('scale(${o.zm})', self.html)

    def test_instagram_preview_uses_profile_photo(self):
        self.assertIn('data:image/jpeg;base64,__PROFILE_B64__', self.html)

    def test_format_buttons_preserve_selection_for_toggle(self):
        self.assertIn('let lastTextRange = null', self.html)
        self.assertIn("document.addEventListener('selectionchange'", self.html)
        self.assertIn("btn.addEventListener('mousedown', e => e.preventDefault())", self.html)
        self.assertIn('return lastTextRange.cloneRange()', self.html)
        self.assertIn('let lastFormatNode = null', self.html)
        self.assertIn('range.intersectsNode(lastFormatNode)', self.html)

    def test_cta_supports_instagram_phone_art(self):
        self.assertIn('class="cta-fixed-bg"', self.html)
        self.assertIn('background: #000', self.html)
        self.assertIn('__CTA_BG_B64__', self.html)

    def test_cta_overlay_uses_pretendard(self):
        cta_start = self.html.index('.cta .c-label')
        cta_end = self.html.index('.cta .c-dot', cta_start)
        self.assertIn("font-family: 'Pretendard'", self.html[cta_start:cta_end])


if __name__ == "__main__":
    unittest.main()
