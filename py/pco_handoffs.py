"""Mic handoffs during a service, driven by Planning Center Live (#122).

A slot carries a **chain**: the position its sync already writes, then one or
more steps -- "hands off to *One Last Thing* when Live reaches the item *One
Last Thing*". When Live reaches the step's item, the card shows the person
Planning Center scheduled in that position.

⛔ An **overlay**, never a write. The sync keeps writing the slot's primary
assignment exactly as before; this only changes what is *displayed*, and is
recomputed from the plan and the Live position. A re-sync therefore cannot
revert a handoff -- there is nothing stored for it to revert.

⛔ **Explicit, never guessed.** The board does not pick a free mic for
somebody. Every chain is one an administrator wrote down.

Stored as one top-level key, `pco.handoffs`:

    [{"slot": 7, "profile": "", "steps": [
        {"position": "One Last Thing", "at_item": "One Last Thing"}]}]

`profile` is a rule set id, or empty for every rule set. A rule set's own chain
for a slot replaces the all-rule-sets chain for that slot, so a special service
can pass mics around differently from a Sunday.

Pure: no HTTP, no config. `pco.py` feeds it.
"""

from typing import Any, Dict, List, Optional

import pco_mapping


def _norm(value: Any) -> str:
    return pco_mapping.normalize_label(value)


def _slot_number(value: Any) -> Optional[int]:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def clean_chains(raw: Any) -> List[Dict[str, Any]]:
    """The stored list with anything unusable dropped. Never raises."""
    out: List[Dict[str, Any]] = []
    for entry in raw if isinstance(raw, list) else []:
        if not isinstance(entry, dict):
            continue
        slot = _slot_number(entry.get('slot'))
        if slot is None:
            continue
        steps = []
        for step in entry.get('steps') or []:
            if not isinstance(step, dict):
                continue
            position = str(step.get('position') or '').strip()
            at_item = str(step.get('at_item') or '').strip()
            if position and at_item:
                steps.append({'position': position, 'at_item': at_item})
        if steps:
            out.append({
                'slot': slot,
                'profile': str(entry.get('profile') or '').strip(),
                'steps': steps,
            })
    return out


def chains_for_profile(raw: Any, profile_id: Optional[str]) -> List[Dict[str, Any]]:
    """The chains that apply to a sync made under `profile_id`.

    ⭐ A rule set's own chain for a slot wins over the all-rule-sets one for
    the same slot; chains for other rule sets are ignored.
    """
    wanted = str(profile_id or '').strip()
    chains = clean_chains(raw)
    by_slot: Dict[int, Dict[str, Any]] = {}
    for chain in chains:
        if not chain['profile']:
            by_slot.setdefault(chain['slot'], chain)
    for chain in chains:
        if wanted and chain['profile'] == wanted:
            by_slot[chain['slot']] = chain
    return [by_slot[slot] for slot in sorted(by_slot)]


def handoff_positions(chains: List[Dict[str, Any]]) -> set:
    """Normalised positions some chain hands a mic to."""
    return {_norm(step['position']) for chain in chains for step in chain['steps']}


def resolve_chains(chains: List[Dict[str, Any]], people: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Fill each step with the person the plan schedules in its position.

    ⚠️ A step nobody is scheduled for keeps an empty name. It is still a real
    point in the service, and a card that switched to nobody would be worse
    than one that never switched -- so `state` below skips it.
    """
    who: Dict[str, str] = {}
    for person in people or []:
        key = _norm(person.get('position'))
        name = (person.get('name') or '').strip()
        if key and name and key not in who:
            who[key] = name
    resolved = []
    for chain in chains:
        resolved.append({
            'slot': chain['slot'],
            'steps': [
                {**step, 'name': who.get(_norm(step['position']), '')}
                for step in chain['steps']
            ],
        })
    return resolved


def _item_index(order: List[Dict[str, Any]], at_item: str) -> Optional[int]:
    wanted = _norm(at_item)
    for index, item in enumerate(order or []):
        if _norm(item.get('title')) == wanted:
            return index
    return None


def state(
    resolved: List[Dict[str, Any]],
    order: List[Dict[str, Any]],
    current_item_id: Optional[str],
) -> List[Dict[str, Any]]:
    """Per slot: who has the mic now (if handed off) and who is next.

    `active` is the last step whose item Live has reached; `next` the first it
    has not. With nothing running, nothing is active and the first step is
    next -- the hint still helps, the switch waits for Live.
    """
    current = None
    if current_item_id:
        for index, item in enumerate(order or []):
            if str(item.get('id')) == str(current_item_id):
                current = index
                break

    out = []
    for chain in resolved or []:
        active = None
        upcoming = None
        for step in chain['steps']:
            if not step.get('name'):
                continue
            at = _item_index(order, step['at_item'])
            if at is None:
                continue
            entry = {'name': step['name'], 'position': step['position'], 'at_item': step['at_item']}
            if current is not None and at <= current:
                active = entry
            elif upcoming is None:
                upcoming = entry
        if active or upcoming:
            out.append({'slot': chain['slot'], 'active': active, 'next': upcoming})
    return out


def next_hint(entry: Optional[Dict[str, Any]]) -> str:
    """"next: Sam at One Last Thing", or ''."""
    if not entry or not entry.get('next'):
        return ''
    nxt = entry['next']
    return f"next: {nxt['name']} at {nxt['at_item']}"


# What the board is showing because of a handoff, by slot. In memory only, by
# design: it is derived, and a restart that forgets it shows the primary
# assignment until Live is next read -- the safe direction to be wrong in.
_OVERLAY: Dict[int, Dict[str, str]] = {}


def apply_overlay(states: List[Dict[str, Any]]) -> List[int]:
    """Replace the overlay; returns the slots whose display changed."""
    fresh: Dict[int, Dict[str, str]] = {}
    for entry in states or []:
        slot = _slot_number(entry.get('slot'))
        if slot is None:
            continue
        active = entry.get('active') or {}
        fresh[slot] = {
            'name': active.get('name') or '',
            'position': active.get('position') or '',
            'hint': next_hint(entry),
        }
    changed = sorted(
        slot for slot in set(fresh) | set(_OVERLAY)
        if fresh.get(slot) != _OVERLAY.get(slot)
    )
    _OVERLAY.clear()
    _OVERLAY.update(fresh)
    return changed


def overlay_for(slot: Any) -> Dict[str, str]:
    number = _slot_number(slot)
    return dict(_OVERLAY.get(number) or {}) if number is not None else {}


def forget_overlay() -> None:
    _OVERLAY.clear()
