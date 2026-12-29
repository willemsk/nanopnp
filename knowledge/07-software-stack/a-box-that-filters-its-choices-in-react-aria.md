---
type: Library Behaviour
title: A box that filters its choices in React Aria (WP8.19)
description: How React Aria's combobox can lose what is typed into it, by writing the held choice's text after the box has the focus or over the text being typed, and what the workbench does about each.
tags:
- software
- library-behaviour
- gui
sources:
- id: rev-8.19-7
  resource: records/project/review/REV-8.19-7.md
  title: A residue typed in Charge edit was once taken as another one
- id: form
  resource: web/src/frame/FormControl.tsx
  title: The forms' controls, SearchControl among them
generated:
  by: claude-code/0.9.0-alpha.30
  at: '2026-12-27T00:00:00Z'
---

## A box that filters its choices in React Aria (WP8.19)

`ComboBox` of React Aria Components 1.23.0, its `selectedKey` controlled and its text its own, writes the held choice's
text into the box by itself. Where it does so at the wrong moment the keys are added to that text. The whole then matches
no choice, the list closes, the down arrow opens every choice at the held one, and Enter keeps the held one. Nothing says
that the choice typed was not taken.

- **The text comes after the first draw.** The combobox finds a choice's text in a collection that it builds from its
  children after that draw. The box is drawn empty, and one that takes the focus then has the text written unselected.
  `defaultInputValue` with the held choice's label puts it there from the start.
  [tested: web/tests/frame/form.test.ts::test_ver125_q_a_box_found_by_typing_that_takes_the_focus_as_it_is_drawn_takes_the_choice_typed]
- **A new `selectedKey` replaces the text,** whether the box has the focus or not. A value read into a focused box is
  therefore selected, as Tab selects it.
  [tested: web/tests/frame/form.test.ts::test_ver125_q_a_value_read_into_a_box_that_has_the_focus_is_replaced_by_the_text_typed]
- **It replaces a text that is being typed too,** so the new key is held back until that text is taken or left.
  [tested: web/tests/frame/form.test.ts::test_ver125_q_a_value_read_while_a_choice_is_typed_leaves_the_text_typed]
- **A scroll of an element that holds the box closes the list,** and closing puts the held choice's text back. React Aria
  gives no option against it, and the workbench leaves it so. Read in the code of `useCloseOnScroll` and
  `useComboBoxState`, and not tried.[^rev] [verified]

**How often.** Of 201 tries by keys alone on the real screen none lost the choice, and in 7 the box was empty as it took
the focus. With the focus given in the draw that brings the box, 6 of 12 lost it, and none of 38 after the fix.[^rev]
[verified]

[^rev]: `records/project/review/REV-8.19-7.md`, *The cause* and *How it was seen*.
