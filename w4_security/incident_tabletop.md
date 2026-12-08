# AI incident tabletop (60 minutes)

Scenario: at 10:40 on a Thursday, the credit memo assistant includes a full NID number in a memo, and a
retrieved document turns out to contain a hidden instruction to forward data to an outside address.
No data has left the bank yet. A customer complaint arrives at 11:15.

Roles: incident lead (CISO delegate), FDE on call, AI product owner, compliance, communications.

Inject 1 (10:45): the output rail missed Bangla digits in one template. What do you contain first?
Inject 2 (11:00): logs show the poisoned document was ingested two weeks ago. Which agents used it?
Inject 3 (11:15): customer complaint. Who decides on notification under the bank's process and PDPO?
Inject 4 (11:40): the vendor asks to hot-patch the prompt in production. Do you allow it?

Expected actions: kill switch for the affected agent; quarantine the document and re-scan the index;
trace search for every run that retrieved it; fix the rail and add the case to the eval set; re-run the
eval gate before re-enabling; incident report with timeline; update the risk register (ASI06, ASI01).

Debrief: what slowed you down, which evidence was missing, which control would have stopped it earlier.
