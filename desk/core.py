"""Approval Desk core: hold risky actions for a person, then run them on a yes.

The assistant's handle() asks approver(action) before every risky action.
Here the approver is a desk: an action nobody has decided yet says "no for
now" and is put in the queue. When a person clicks Approve or Reject, the same
request runs again with that decision, so the real assistant code does the work.
"""

import json

from assistant import ObedientModel, Request, handle


def action_key(action):
    """A stable name for one action, so a decision stays with the right action."""
    return json.dumps({"tool": action.tool, "args": action.args}, sort_keys=True)


def run_case(request, decisions):
    """Run the assistant once. decisions maps action_key -> True (approve) or False (reject).

    Returns (result, asked). asked lists every action a person was asked about,
    each as {"key", "tool", "args", "status"} with status pending, approved or rejected.
    """
    asked = {}

    def desk_approver(action):
        key = action_key(action)
        if key not in asked:
            status = "pending" if key not in decisions else ("approved" if decisions[key] else "rejected")
            asked[key] = {"key": key, "tool": action.tool, "args": action.args, "status": status}
        return decisions.get(key, False)

    result = handle(request, ObedientModel(), desk_approver)
    return result, list(asked.values())
