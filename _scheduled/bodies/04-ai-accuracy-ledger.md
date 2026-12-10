# My AI accuracy ledger: what changed when I made my bots cite their sources

AI makes mistakes. You know that. What I want to talk about is what you do with the mistakes.

Noticing them and moving on doesn't scale when you have a team of about 18 bots. So in November I started keeping an accuracy ledger. It's a short list of mistakes my bots actually made, each with a number, each with a fix, and each with a date to check whether the fix worked.

## The ledger

It has six entries so far, labeled ERR-01 through ERR-06. In plain words:

- **ERR-01.** A stale handoff note was treated as current.
- **ERR-02.** The Chief of Staff passed along claims without naming a source.
- **ERR-03.** My nightly memory sync didn't tell the difference between an email that was sent and one that was only a draft.
- **ERR-04.** Some routines logged "delivered" even though the handoff had been aborted. That happened over a few days in early November.
- **ERR-05.** A draft went out with a placeholder still unfilled, where an amount should have been.
- **ERR-06.** The log's "Which AI" field credited the wrong AI.

None of these is dramatic. They're all the kind of mistake a busy human would make too. The difference is that an AI makes them at speed and with confidence, and doesn't feel bad about it afterwards.

## How a mistake becomes a rule

My Security Officer bot keeps the ledger. When an error is found, it gets a number and a proposed fix. I approve the fix, and it goes to the bot that owns the problem. On November 28, I approved the fixes for all six, and the Chief of Staff applied four of them to its routines and its memory that same day.

The big change was a standing rule I set on November 25. Before any bot reports a fact to me or to another bot, it has to check the fact at its real source: an email, a calendar entry, a record, a document, a web page. Every factual report has to name that source and carry a tag, Verified or Unverified. If something can't be confirmed, the bot says so, and it doesn't present it as fact. A report that comes back without a source or a tag gets returned.

I like this rule because it's checkable. I don't have to judge whether a bot sounds right. I look for the source and the tag.

## Did it work?

This is the part most people skip. Fixes that are never re-checked are just wishes.

On December 1, my Chief of Staff ran a monthly review of the whole bot team and tested two of the fixes against the data:

- **ERR-06 worked.** Every one of the 26 log rows written since the fix says the right AI. Earlier in November, 5 rows were blank, 7 said "Other," and 1 named a different bot.
- **ERR-02 partly worked.** Of those same 26 rows, 14 carried a Verified or Unverified tag. That's 54 percent. Better than before, and not good enough.

The review also found that a piece of wording the fixes called for was still missing from seven routine prompts. So the list of things to finish got longer, not shorter. I'm telling you that because I think it's the honest version of how this goes. You make a fix, you measure it, and you find out how much is still left.

I didn't count the leftovers as failure. A ledger that only ever records wins isn't a ledger.

## What to take from this

1. **Number your mistakes.** A named error is much easier to fix than a general sense that "the AI is sometimes wrong."
2. **Fix the rule, not just the instance.** Each ledger entry leads to a changed instruction, not only a corrected answer.
3. **Require sources and tags.** It makes honesty visible.
4. **Re-check on a date.** Put the check on the calendar when you make the fix.
5. **Say what's still broken.** Partial results are fine. Hidden ones aren't.

You can do all of this with one assistant and a notes page. A table with four columns is plenty: what happened, what changed, who owns it, and when you'll check.

## The bigger idea

I don't trust my bots because they're perfect. I trust them because I can see how they fail, and what we did about it. That's how I'd want to work with any person on my team, and it turns out to work for software too.

## Start with the $100 Live Group Quickstart

If you want an AI setup where mistakes get caught, written down, and fixed instead of quietly repeated, the safety rules go in from the first session.

The **$100 Live Group Quickstart** is a live build for up to 12 people. Group format only, no custom 1-on-1 builds at this price. It's four 90-minute sessions, or a 90-minute workshop plus starter pack. You leave with three working daily automations, safety rules installed from day one, and recordings and templates to keep. The group is capped at 12 seats so everyone can build live.

My guarantee: leave the last session with three automations running, or join the next cohort free. Still not running after that? A full $100 refund. That's a delivery promise, not a countdown.

Details and sign-up: https://lutherdcline.com/keelhouse
