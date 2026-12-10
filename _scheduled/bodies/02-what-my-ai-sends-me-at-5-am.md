# What my AI sends me at 5 AM, and why I still make every call

Every morning at 5 AM Central, a routine I set up starts putting together a briefing for me. By the time I'm up, it has read the places I'd otherwise check by hand. I want to walk you through what's in it, what it's allowed to do, and where it has let me down, because the last part is the most useful.

## What the briefing reads

It's a scheduled routine run by my Chief of Staff bot. Each run, it reads:

- My Google Calendar, for today and the next seven days
- Gmail, for what's come in, gone out, and sat in drafts since the last briefing
- A read-only view of my money, which it can look at but can't touch
- Web search, for news on what's happening in AI
- My Notion activity log and my commitments list

The charter also gives it a household admin section: bills due, renewals, and deliveries. The money bot still owns payment alerts. The briefing just makes sure I see the thing that's about to matter.

## What it is not allowed to do

It doesn't send anything. It doesn't pay anything. It prepares, and then it hands the result to me. The routine's own log line says it was prepared and handed off for delivery. That wording matters. The briefing is a document for me to read. It's not an agent running around acting on my behalf.

That's the whole design principle. A good morning briefing is a read-only job. The moment it starts replying to email or moving money, it's a different thing, and it needs a different level of trust.

## Every briefing names its sources

At the end of each run, the routine writes a line in my activity log saying what it read and whether it's confident. Here's the shape of it, taken from real entries: it lists the calendar, Gmail, and the read-only money feed it read, says it checked against those sources, and adds that the bank feed may lag behind the bank's own app.

Notice that last part. The bot told me ahead of time that one of its sources can be a little behind. I'd rather get that caveat in the log than discover it myself at 9 AM.

Another entry is tagged Unverified. The note said the news items came from aggregator sites and the bot wasn't claiming more than that. That's exactly what I want. A news summary from an aggregator is fine for a quick read. It's not something I should repeat to anyone as fact without checking.

I made that a standing rule for all my bots: verify every fact at its real source, name the source, and tag the report Verified or Unverified. I'll cover how that rule came about in a separate article.

## Where it broke

I promised you the useful part. On one Sunday, the briefing ran and left no log entry at all. Later that month, one run's log step failed because the routine was pointing at the wrong Notion link. The briefing itself was fine. The record of it wasn't.

Those gaps surfaced in my audit review, which checks that every scheduled run left a trace. The fix was small. The routine was corrected and the missing row was backfilled the same day. If I had only looked at the briefings and never at the log, I'd have missed it.

I think this is where most people stumble with automation. They check whether the output looks good and never check whether the run was recorded. A routine that works but can't be audited is a routine you're taking on faith.

## How to build a small version yourself

You don't need my setup. Here's the simplest honest version:

1. **Pick three sources.** Your calendar, your inbox, and one more. That's enough.
2. **Keep it read-only.** Let it look. Don't let it send or spend.
3. **Keep it short.** If you can't read it in a couple of minutes, it won't get read.
4. **Make it name its sources.** One line at the bottom: what did you read, and how sure are you?
5. **Log every run,** even the days when nothing new turned up. A quiet day is still a run.

Do those five things and you have something you can trust, because you can see how it works.

## The point

The briefing doesn't make my decisions. It makes sure that when I sit down, I'm deciding with the right information in front of me instead of hunting for it. I still read it, I still approve what needs approving, and I still make every call.

## Start with the $100 Live Group Quickstart

If you want a morning briefing like this one, a short, read-only summary that names its sources and waits for your yes, it's one of the first things we build together.

The **$100 Live Group Quickstart** is a live build for up to 12 people. Group format only, no custom 1-on-1 builds at this price. It's four 90-minute sessions, or a 90-minute workshop plus starter pack. You leave with three working daily automations, safety rules installed from day one, and recordings and templates to keep. The group is capped at 12 seats so everyone can build live.

My guarantee: leave the last session with three automations running, or join the next cohort free. Still not running after that? A full $100 refund. That's a delivery promise, not a countdown.

Details and sign-up: https://lutherdcline.com/keelhouse
