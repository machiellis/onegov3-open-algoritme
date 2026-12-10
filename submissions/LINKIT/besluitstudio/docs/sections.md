# Section ids in the interactive view

Every section of the view has a stable `data-sectie` attribute. Simulation findings (`Bevinding.sectie`) must use one
of these ids; the list is also in `besluitstudio/web/sections.txt` (one per line, used for validation).

| id | What the resident sees |
|---|---|
| `tijdlijn` | Earlier messages (completed phases), below the current message |
| `understand.kernzin` | The core message: headline sentence plus body |
| `understand.termijn` | Deadline bar with countdown |
| `understand.documenten` | Letters received in this phase, with the original text |
| `understand.waarom` | The decisive facts, each with "Dit klopt niet" |
| `understand.gegevens` | Other facts used |
| `understand.wat_als` | What would change the outcome |
| `understand.wat_nu` | What you can do now |
| `understand.computer` | Was a computer involved, who is responsible |
| `trust.controlecode` | Check code and Merkle proof |
| `trust.inzage` | Who used my information (Logboek Dataverwerkingen, mock) |
| `act.aanvullen` | Send more information |
| `act.bezwaar` | Objection with pre-filled form |
| `act.beroep` | Go to court |
| `act.correcties` | Correction requests sent |
| `support.status` | Case status |
| `support.contact` | Talk to a person, call-back |
| `support.hulp` | Free help, give someone access |
| `support.vorm` | Paper, read aloud, language |
| `whatif.vooraf` | Pre-check before applying |
| `taal.fallback` | Notice when the text isn't available in the chosen language |
