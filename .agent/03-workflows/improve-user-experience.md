# Improve User Experience

> Workflow for improving UIs and interaction smoothness.

---

## Context Expansion (ADR-007)

Before UI changes, load only the guidance that materially applies:
1. Inspect the existing UI patterns and project conventions first.
2. Use `wiring-registry.md` to discover relevant security/API/architecture resources when needed.
3. Load frontend prompts only when they add value for the detected framework.
4. Grep targeted references for actual risks such as XSS, payload shape, accessibility, or API behavior.
5. Do not require REF/CONST comments in production UI code; record material compliance in evidence/review notes.

---

## Step 1: Assess the Current State
1. What screens/pages are targeted?
2. What current problems do users face?
3. What are the most-used actions?

---

## Step 2: Interaction Improvements

### Action buttons:
- ✅ Disable the button during processing (with a loading indicator)
- ✅ Confirm before destructive operations (delete, state change)
- ✅ Clear success message after every operation
- ❌ Never disable a button without showing why

### Forms:
- ✅ Real-time validation while typing
- ✅ Error messages next to the offending field (not only at page top)
- ✅ Auto-save drafts in long forms
- ✅ Auto-focus on the first field

### Lists & tables:
- ✅ Pagination or infinite scroll for every list
- ✅ Clear search and filtering
- ✅ Clear empty state with a suggested action
- ✅ Sensible default ordering (usually newest first)

---

## Step 3: Visual Improvements

### Loading states:
- ✅ Skeleton loaders instead of blank screens
- ✅ Progress bars for long operations
- ❌ No context-free surprise spinners

### Responsive:
- ✅ Works on phone, tablet, and desktop
- ✅ Content priorities adapt to screen size
- ✅ Lists collapse into dropdown menus on small screens

### Accessibility:
- ✅ Sufficient color contrast (WCAG AA at minimum)
- ✅ Every image has alt text
- ✅ Keyboard navigation works

---

## Step 4: Verification
1. Test across desktop and mobile viewports (including narrow ~375px screens) in both light and dark themes
2. Test failure scenarios (slow/offline network, empty data, validation errors)
3. Prefer computed layout/DOM metrics over stacking excessive screenshots in context
4. Update `04-memory/project-context.md`

---

## Optional Product & UX Craftsmanship Annex (UI Projects Only)

> Applies **only** to projects with user-facing interfaces. Keep excluded from core backend, CLI, or library governance.

1. **Smart Defaults**: Pre-configure obvious settings intelligently without over-assuming or injecting fake/placeholder data.
2. **One-Click Actionable Guidance**: Every error, missing prerequisite, or empty state directs the user straight to the fix — zero walls of text and zero raw technical error dumps.
3. **Two-Layer Progressive Disclosure**: Keep ~95% of routine daily work clean with minimal clicks; place deep configuration and governance controls in a secondary advanced layer.
4. **Zero Bloat**: Every rendered element must serve a concrete user function — eliminate decorative filler and redundant chrome.
5. **Single Logical Place**: Avoid duplicating the same action or setting across multiple screens or menus.
6. **Craftsmanship & Accessibility**: Maintain verified contrast in light and dark themes (never convey state by color alone), clean print/export output where applicable, and complete loading, empty, and error states.
7. **Self-Guiding Interface**: Pair complex workflows with concise, contextual, up-to-date inline guidance.
8. **Mobile-First Ergonomics**: Zero horizontal overflow on small screens, comfortable touch targets (≥ 44px), and verified behavior across desktop/mobile viewports and light/dark modes.

