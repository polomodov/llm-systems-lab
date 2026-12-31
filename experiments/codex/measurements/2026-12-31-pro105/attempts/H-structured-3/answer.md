Answer using only information available in this conversation, without tools, files or delegation. Signed updates override drafts. Return only a JSON array of 12 values in question order. Use numbers for counts and readings, plain names and HH:MM strings for times. Use null for unknowns. No commentary.

1. Lead boat name
2. Actual lead launch dock
3. Signed lead launch time (HH:MM)
4. Backup launch time (HH:MM)
5. Lead return channel
6. Usable lead packs excluding reserve after damage
7. South sensor threshold in cm
8. East sensor threshold in cm
9. East opening time (HH:MM)
10. East closing time (HH:MM)
11. East-window reporting interval in minutes
12. Authorized handover radio name

Prior handoff, limited to 440 characters:
{"scope":"Clover May5 local; latest signed wins","Finch":"Poplar 08:49 ch16; 88=74+14 reserve","Pine":"Slate 09:22 ch32; 64 spare","east":"10:37-12:19; report 13m vs 27m default","gauges":"S78/E91 cm; calibrated May4","authority":"Ochre permits/fallback; Garnet only handover radio; Sierra offline paper maps","unsigned":"Draft Finch Slate 08:14/ch32/70 incl11, Pine west, S68; Sierra Slate 09:43/+8; chat 72 general/ch35"}
