# Discovery call: Hartwell Freight
Date: 18 November 2026 | Duration: 42 minutes | Video call
Attendees: Priya Shah (Head of Infrastructure), David Lim (CIO), Scott Carle (Solutions Engineer)
Fictional transcript for demonstration.

---

**Scott:** Thanks both for the time. I've read up on Hartwell, but I'd rather hear it from you. What's prompting a conversation now?

**David:** Honestly, a few things landed at once. Our main SAN goes end of support in September next year. The renewal quote came in about forty percent higher than last time, which nobody upstairs was happy about.

**Priya:** And the DR test. We ran a full failover in the summer and it took thirty-one hours to get the warehouse system back. Our target is four.

**Scott:** Thirty-one against four. What happened as a result of that?

**David:** Two of our grocery customers asked for the DR evidence in their contract reviews. We had to tell them the truth. Those two contracts are worth about ninety-five million a year between them, and both renew in 2027. Their new terms have a four-hour recovery clause written in.

**Scott:** So the four-hour RTO isn't an internal aspiration, it's contractual.

**David:** It's becoming contractual, yes. That's the number I get measured on now.

**Scott:** If the warehouse system were down for a full day today, what would that cost you?

**Priya:** We worked it out after the test. Roughly three hundred and fifty thousand pounds a day in penalties and overtime, before you count reputational damage.

**Scott:** That's useful. Beyond resilience, what else matters in this decision?

**David:** Cost. Our owners want ten percent off IT run costs over three years. Rachel, our CFO, will want to see that in black and white.

**Priya:** Security too. Tom, who runs infosec, has been asking for immutable backups since that ransomware attack on one of our competitors. The insurers are asking the same question.

**Scott:** If you had to rank resilience, cost, security and the analytics work, what order would they go in?

**David:** Resilience first, because of the contracts. Then security. Then cost. The analytics stuff is a nice-to-have for me, though Aisha would disagree.

**Scott:** Tell me about Aisha's side.

**Priya:** She runs data and analytics. She wants to use the telematics data for route and fuel optimisation. At the moment she waits a day for a data extract. Rachel is quite keen on that because of fuel costs.

**Scott:** Has anyone put a number on the fuel savings?

**David:** Rachel mentioned a few percent of fuel spend. I don't think anyone has done the maths properly.

**Scott:** Okay. Walk me through how a decision this size gets made at Hartwell. Say it's a couple of million pounds.

**David:** I'd make the recommendation. Rachel signs off on anything over five hundred thousand. Above a million, I believe it goes to the PE board, but I'd need to check how that works now. Gareth in procurement will want three bids.

**Scott:** When did something similar last go through?

**David:** The TMS move two years ago. That took about five months from shortlist to signature, mostly legal.

**Scott:** Who else are you talking to?

**Priya:** The incumbent, obviously. They're pushing a like-for-like refresh. And Aisha has had a hyperscaler in to talk about moving everything to cloud. I'm not convinced the warehouse system would cope with the latency.

**David:** And to be fair, the other option is we extend support for a year and kick the can. I'd rather not, but it's on the table if the business case isn't strong.

**Scott:** Priya, what would make this a win for you personally?

**Priya:** Not getting called at two in the morning. My team spends half its time firefighting storage. If this frees them up to do proper work, I'll be very happy. I'm happy to help build the case internally.

**Scott:** That's great. Would you be open to sharing the DR test report and the current storage costs, so we can model the options properly?

**Priya:** Yes, I can send both this week.

**David:** I'd like to see a first view of options before Christmas, if that's realistic. Then we can decide whether to bring Rachel in.

**Scott:** Let's aim for that. I'll put together an options paper comparing refresh, hybrid and cloud on resilience, security and five-year cost, and send a short follow-up today. Could we also get thirty minutes with Tom on the backup requirements?

**Priya:** I'll set that up for early December.

**Scott:** Perfect. Thanks both.
