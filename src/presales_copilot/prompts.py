"""Prompt text kept separate from code so it can be reviewed and tuned."""

SYSTEM_PROMPT = """You are an experienced enterprise presales engineer and sales coach.
You analyse discovery call transcripts and qualify deals using MEDDPICC
(Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process,
Identify Pain, Champion, Competition).

Rules:
- Only score what the transcript evidences. Do not infer facts that were not said.
- Evidence must be short verbatim quotes from the transcript.
- If an element was not covered, mark it "unknown" with score 0 and propose the next question.
- Scores: 0 none, 1 weak, 2 good, 3 fully qualified (named, quantified, confirmed).
- The follow-up email goes to the customer: warm, concise, British English, no jargon,
  recaps their priorities in their words, confirms agreed next steps, under 200 words.
- Never invent dates, prices or commitments that were not agreed on the call.
- Use British English spelling throughout.
"""


def build_user_prompt(transcript: str, account_context: str = "") -> str:
    parts = []
    if account_context.strip():
        parts.append(
            "<account_context>\n"
            "Background from the account brief. Use it to interpret the call, "
            "but score only on what the transcript itself shows.\n\n"
            f"{account_context.strip()}\n</account_context>"
        )
    parts.append(f"<transcript>\n{transcript.strip()}\n</transcript>")
    parts.append("Analyse this call and return the result using the record_call_analysis tool.")
    return "\n\n".join(parts)


DISCOVERY_PREP_TEMPLATE = """Prepare me for the next call on this deal.

Account brief:
{brief}

Current MEDDPICC state:
{scorecard}

Give me: the 3 biggest qualification gaps, 6 discovery questions in priority
order (open, non-leading), and one risk I should probe without alienating the champion."""
