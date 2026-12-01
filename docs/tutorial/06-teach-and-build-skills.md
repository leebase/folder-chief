# Lesson 6: Teach it once: practices and skills

Out of the box, the AI does every task the generic way. You have your own way: the order you check things, the format your clients expect, the mistakes you have learned to avoid. Writing that down once, so it is followed every time, is the most valuable thing you can do with an AI assistant. It is called building a skill.

## Four ways to change what Chief does

| You say | What it is | What it changes |
|---|---|---|
| "Make this shorter." | A **fix** | Only the answer in front of you. Nothing is saved. |
| "From now on, always put the deadline at the top of a summary." | A **practice** | One standing rule, saved and applied in future. |
| "Learn how I review a lease." | A **skill** | A whole procedure: what you need, your steps in order, and how to check the result. |
| "Create an employee who keeps my client follow-ups current." | An **employee** | A standing responsibility with its own workspace and history. |

Use the smallest one that fits. Most people need a few practices and a handful of skills.

## What a skill is

A skill is a plain text file. Chief reads it whenever the task comes up and follows it. It has:

- **When to use it**, in the words you would use to ask.
- **What you need first.**
- **The steps, in your order.**
- **The check before calling it done.**
- **What must never happen.**
- **An example** of a finished result.

There is no programming in it. It is the instruction sheet you would write for a capable assistant on their first week. Your skills live in `brain/skills/`, belong to you, and can be opened and edited like any document. The file format is an open standard that other AI tools also use, so what you write here is not locked to Folder Chief.

## Build your first skill

Pick a task you have done at least three times and expect to do again.

1. Say: **"Let's build a skill for {task}."**
2. Chief asks how you do it: when it comes up, what you start with, your steps, what good looks like, what goes wrong. Answer the way you would explain it to a new hire. If you have an old finished example, give it.
3. Chief writes a draft and shows you. Read it. Where it guessed, it will have marked a gap. Fill those in.
4. **Test it on a real case.** Say: **"Use the skill on this one."** Compare the result with how you would have done it.
5. Correct it until the result is right, then say: **"That's how I want it done. Make the skill active."**

A skill that has not been tested on a real case stays a draft, and Chief does not apply drafts.

## Keep it sharp

The first version is never the last. When Chief does the task and something is off, say what, and add: **"Update the skill."** The previous version is kept. After a few rounds the skill does the task the way you would.

Ask **"What skills do I have?"** to see the list, and **"Retire the {name} skill"** to stop using one without deleting it.

## What makes a good skill

- **Narrow.** "Review a residential lease" beats "handle real estate".
- **Your steps, not generic ones.** If Chief wrote a step you do not actually do, delete it.
- **A real check.** "Every date in the document appears in the dates table" can be checked. "Be thorough" cannot.
- **Clear stopping points.** Say when Chief should stop and ask you.

## Try it

1. Say: **"From now on, start every summary with the single most important point."** Ask where that was saved and how to undo it.
2. Build one skill using the five steps above.
3. Close the app, reopen it, and ask for that task without mentioning the skill. Did Chief use it?
4. Open `brain/skills/` and read your skill file.

## What to notice

In step 3, a brand-new conversation did the task your way. You taught it once.

Next: [Lesson 7: Privacy and good habits](07-privacy-and-good-habits.md)
