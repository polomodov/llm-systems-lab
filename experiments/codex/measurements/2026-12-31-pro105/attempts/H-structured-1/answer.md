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
{"date":"May 3 local","lead":"Kestrel Walnut 08:47 ch14;64 usable/12 reserve/52 general","backup":"Opal Flint 09:20 ch30;38 spare","east":"10:35–12:17;11min reports;65cm","south":"52cm","gauges":"calibrated May 2;25min default reports","authority":"07:55 latest signed;Prism-only handover;Citrine permits/fallback;Delta paper maps","unsigned":"lead Flint 08:12/09:41,44 packs/9 reserve,+6,46 general,ch30/33;Opal west;south 42cm"}
