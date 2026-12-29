# Evidence guide

A portfolio lab is convincing when another technician can follow the design, rebuild it, and see proof that it worked.

## For each lab, capture

- **Before:** the objective and the planned IP/configuration table.
- **Build:** key configuration screens, with secrets hidden.
- **Proof:** successful validation commands and one deliberate failure/recovery test where the lab calls for it.
- **Reflection:** 150–300 words covering a problem encountered, the test that isolated it, the fix, and one improvement for a production version.

## Screenshot rules

- Crop to the relevant window.
- Hide passwords, keys, email addresses, public IPs, and browser tabs.
- Name files descriptively: `02-dhcp-lease-office-client.png`, not `Screenshot 12.png`.
- Keep the original command output in a `.txt` or `.md` file when possible; text is searchable and easier to review than an image.

## Completion rule

Change a lab status from **Build-ready** to **Completed** only after every required validation item passes and the evidence is committed.
