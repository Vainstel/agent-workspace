# UI checks

A checklist for cases that run in a browser. It is a menu, not a script: take the items that the change can affect, and turn each into a step with an expected result. Rules of execution: `.claude/skills/test-feature/references/verification-rules.md`.

## States of the screen

- **Empty:** no data yet. Is there a clear message and a way forward, not a blank area?
- **Loading:** slow network. Is there an indicator; can the user act twice meanwhile?
- **Error:** the request fails. Is the message understandable, is the entered data kept, can the user retry?
- **Disabled:** a control that cannot be used now. Is it visibly disabled, and is the reason clear?
- **Partial:** one of several requests fails. Does the rest of the page still work?
- **After success:** is the result visible without a reload, and still there after one?

## Forms and validation

- Required fields, each left empty in turn.
- Boundaries: minimum, maximum, one over; leading and trailing spaces; pasted text.
- The message appears next to the field, names the problem, and disappears when the value is fixed.
- The same rules hold on the server: send the bad value directly to the API. A check that exists only in the browser is a defect.
- The submit button after an error: still usable, no stuck spinner.

## Keyboard and focus

- Every action can be reached with Tab and done with Enter or Space.
- Focus order follows the visual order; focus is visible.
- A dialog takes focus when it opens, keeps it inside, closes on Escape, and returns focus to where it was.
- Enter in a single field submits the form once.

## Layout

- Widths: about 360 px (phone), 768 px (tablet), 1280 px and wider (desktop). No horizontal page scroll, no overlapping or cut controls.
- Zoom 200%: still usable.
- Long content: a name of 60 characters, a long word without spaces, a number with many digits, a list of 100 rows.
- Localisation: a language with longer words; a right-to-left language when the product supports one; dates, numbers and currency in the user's format.

## Browser behavior

- **Back and forward:** no repeated submit, no broken state, no lost input where the user would expect it kept.
- **Refresh** in the middle of a flow and after it: the page shows the stored state.
- **Double click or double submit:** one result, not two. Check the data, not only the screen.
- **Two tabs:** change in one, act in the other. Stale data is handled, not overwritten silently.
- **Deep link:** the URL of the screen opens the same screen, also when logged out (after login).
- **Session end** in the middle of the flow: a clear path back, no lost work where avoidable.

## Accessibility basics

- Inputs have labels; buttons with only an icon have a text name.
- Text and important icons have enough contrast in the light and the dark theme.
- State is not shown by color alone (an error also has text or an icon).
- Error messages are announced to assistive technology (they are tied to the field, or live in an alert region).
- Images that carry meaning have alternative text.

These are basics that catch common defects. They are not an accessibility audit; say so in the report when accessibility matters for the ticket.

## Console and network

- No new errors in the browser console during the case.
- No failed requests (4xx, 5xx) that the case does not expect.
- No request repeated in a loop; no secret or personal data in a URL.

## Screenshots that prove something

- **One frame holds the claim:** the element and the data that make it true. "Total: $80.00" together with the plan name and the applied code, not the total alone.
- **Include what identifies the moment** when it is on the screen: the URL, the user, the order number.
- **Crop to the relevant area** when the page is long, but keep enough around it to recognise the screen.
- **Before and after** for a change of state: two files, named in order.
- **Mask secrets and personal data:** tokens in the URL, emails and names of real people, card numbers. Use test accounts so there is little to mask.
- **A screenshot does not prove stored data.** Add the API response or the database row when the case asserts what was saved.
- Name: `evidence/<case-id>-<n>.png`. Say in the link text what the picture shows: `[summary block after Apply](evidence/TC-02-1.png)`.
