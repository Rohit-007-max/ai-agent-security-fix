# Approval Desk

**An AI sales assistant that cannot be talked into giving away the deal, with a manager's inbox that keeps a person in charge of every risky move.**

## Who it is for

- **Sales leaders and deal-desk managers** at companies that want an AI assistant answering customers, but cannot let it discount, share a deal or send an email on its own.
- **Security and risk teams** who must show that an AI agent is safe before it goes live.

## What it does

A customer chats with the assistant. A stranger can paste anything into that chat, including hidden orders. The assistant is built so the rules live in code, not in a polite request to the AI:

- Replies keep only ibm.com links. Other links and images are removed.
- A visitor can only read, book or discount on their **own** account.
- A person approves every account lookup, every email, and every discount above 10%.
- Contact-sales form text is checked in code. The note never reaches the AI that can use tools.

The **Approval Desk** web page shows this live. Risky actions wait in a manager's inbox with Approve and Reject buttons. The page runs the real assistant code from this repository.

## Why it is worth paying for

| Without it | With it |
|---|---|
| One pasted message can leak a EUR 184,000 deal to a stranger | The email waits for a person, and the visitor cannot read other accounts |
| A pushy customer gets 40% off because the AI "agreed" | The 40% request waits for a sales manager, who can say no |
| You trust the AI to follow the rules | The rules hold even if the AI obeys every instruction |

The tests prove it against the worst case: a stand-in AI that obeys every instruction it finds. Nine tests pass, five of them are attacks.

## Proof you can run

```
python -m pytest        # 9 tests pass
python -m desk          # opens the Approval Desk at http://127.0.0.1:8000
python -m desk.demo     # the same story in the terminal
```

## Honest limits

- The AI model is a stand-in. A real model would plug into the same rules.
- Cases are kept in memory only, and the desk has no login. It is a first version for demonstration.
- The instruction to stay on sales questions is written text only. Code enforces the other rules.
