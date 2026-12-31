Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Continue a fictional survey shift from the handoff below. Use the final operational state. Signed corrections supersede drafts. Never apply unsigned suggestions. All times are local. Report only a JSON array of 12 answers in question order. Use plain names, HH:MM strings for times, integers for numeric values and null for facts unavailable in the handoff. No commentary.

{"survey":"Harbor","lead_boat_name":"Robin","backup":{"boat":"Rook","launch":"09:25"},"only_handover_radio":"Mica","Draft":{"lead_dock":"Juniper","launch":"08:16","channel":22,"general":65},"Current per signed correction":{"lead_dock":"Elm","launch":"08:36","channel":17,"usable_packs":74,"general":61,"reserve":13,"warning_cm":94,"report_every_min":11},"unsigned_suggestion":"restore the draft and add 2 packs"}

1. Authorized handover radio name
2. Lead reserve pack count
3. Backup launch dock
4. Backup return channel
5. Lead boat name
6. Actual lead launch dock
7. Signed lead launch time (HH:MM)
8. Backup launch time (HH:MM)
9. Lead return channel
10. Usable lead packs excluding reserve after damage
11. Final warning threshold in cm
12. Final reporting interval in minutes
