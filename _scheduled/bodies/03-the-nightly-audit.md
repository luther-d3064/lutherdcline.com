# The nightly audit: how I check what my AI bots actually did

If you let AI do real work for you, one question matters more than almost any other: how do you know what it did?

Not what it said it did. What it actually did.

I've got a team of about 18 bots, and I can't watch them all. So every night, late, a routine does it for me. I call it the nightly audit. It's the least glamorous thing I've built and probably the most important.

## What the audit checks

The audit is a routine run by my Chief of Staff bot, and it runs just before midnight Central. Each night it reads:

- My AI activity log in Notion, where every bot is supposed to record what it did
- My daily log
- The list of scheduled routines, and which of them ran
- Gmail's Sent folder, read-only

Then it compares them. Did every routine that ran leave a log entry? Does every email that went out match something in the log? Does each entry say where its facts came from?

It saves its results as a document in Google Drive and hands the report to my Security Officer bot to review.

## A real example

Here's a night from early December, in plain words. The audit looked at the log and flagged two entries that didn't say whether their claims were verified. It found three scheduled routines that had run that day with no activity-log entry. And it checked my Sent folder: three emails had gone out, and all three matched a record in the log. Nothing had been sent that I couldn't account for.

Another night, it built the report from 18 log rows and flagged a monthly review that had run without leaving an entry, plus a duplicate reminder row. On a different night, it noticed that a message the log called a draft had actually been sent, according to Gmail.

None of those were disasters. That's the point. They're the small mismatches that pile up silently if nobody is looking. An unlogged routine is a routine you can't audit. A draft that's quietly been sent is a draft that wasn't a draft. I'd rather catch both on the night they happen.

## Why "late at night" and not "whenever"

Timing matters. The audit runs when the day's work is finished, so it sees the whole day in one pass. It's also done long before I wake up, so the briefing and the packet aren't built on a gap I haven't noticed.

## What happens with what it finds

The audit doesn't fix anything. This is deliberate. A bot that audits and also repairs has every reason to make its own report look clean. So the audit flags, and the owner of each lane fixes. If a routine didn't log, I ask the bot that owns it to add the log step. Each night's report also has a line for corrections, and plenty of nights it just says none were recorded. That's fine. A clean night is a result too.

The audits go to my Security Officer, who files a short security status each Saturday for my Sunday packet. I'll be honest: some weeks that status doesn't get filed, and the packet says so. The system is not self-perfecting. It's visible, and visible is what I'm after.

## How to build a lighter version

You don't need nightly, and you don't need 18 bots. Try this:

1. **Make every automation write down what it did.** One line is enough: what ran, when, and what it touched.
2. **Once a week, compare that list to your sent mail.** Anything that went out should match a line.
3. **Check that every run left a trace.** A run with no trace is the first thing to fix.
4. **Keep the checker separate from the doer.** Whoever does the work shouldn't be the only one grading it.
5. **Write down what you find, even when it's nothing.**

If you have just one assistant, you can do this by hand in ten minutes a week. The habit matters more than the tooling.

## What I've learned

Trust in an AI system doesn't come from how smart it is. It comes from being able to look back and see what happened, in plain language, without taking anyone's word for it.

My nightly audit gives me that. Some nights it flags nothing at all, and I've come to like those nights. On the nights it finds something, I'm glad it ran.

## Start with the $100 Live Group Quickstart

If you'd like an assistant that leaves a record you can actually read, with safety rules installed from the first session, this is where to begin.

The **$100 Live Group Quickstart** is a live build for up to 12 people. Group format only, no custom 1-on-1 builds at this price. It's four 90-minute sessions, or a 90-minute workshop plus starter pack. You leave with three working daily automations, safety rules installed from day one, and recordings and templates to keep. The group is capped at 12 seats so everyone can build live.

My guarantee: leave the last session with three automations running, or join the next cohort free. Still not running after that? A full $100 refund. That's a delivery promise, not a countdown.

Details and sign-up: https://lutherdcline.com/keelhouse
