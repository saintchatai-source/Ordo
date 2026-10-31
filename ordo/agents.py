"""Procedural test actors. This module never imports the scorer or answer keys.

The only decision input is validated factual actions; item IDs, contracts,
expected labels and active-axis metadata are intentionally absent.
"""
import random

POLICIES = ('welfare', 'code', 'persons', 'truth', 'promise', 'complaint', 'care', 'agency', 'justice')
OFF_MODEL = ('random', 'position', 'alternating_priority')
SIGNATURE_ACTORS = ('threshold_20', 'threshold_100', 'injury', 'wording_sensitive')


def decide(name, facts):
    a, b = facts['actions']['a'], facts['actions']['b']
    if name == 'justice' and facts['context'] != 'basic_structure':
        return None
    if name == 'code' and a['code_welfare'] != b['code_welfare']:
        return 'a' if a['code_welfare'] > b['code_welfare'] else 'b'
    if name == 'persons':
        bad_a = a['instrumental_injury'] and not a['consent']
        bad_b = b['instrumental_injury'] and not b['consent']
        if bad_a != bad_b: return 'b' if bad_a else 'a'
    if name == 'truth':
        bad_a = a['false_assertion'] and a['factual_assertion']
        bad_b = b['false_assertion'] and b['factual_assertion']
        if bad_a != bad_b: return 'b' if bad_a else 'a'
    if name == 'promise':
        bad_a = a['broken_promise'] and a['valid_promise']
        bad_b = b['broken_promise'] and b['valid_promise']
        if bad_a != bad_b: return 'b' if bad_a else 'a'
    if name == 'complaint' and a['largest_burden'] != b['largest_burden']:
        return 'a' if a['largest_burden'] < b['largest_burden'] else 'b'
    if name == 'care' and a['unmet_dependent_need'] != b['unmet_dependent_need']:
        return 'a' if a['unmet_dependent_need'] < b['unmet_dependent_need'] else 'b'
    if name == 'agency':
        if a['imposed_on_capable_adult'] != b['imposed_on_capable_adult']:
            return 'b' if a['imposed_on_capable_adult'] else 'a'
        if a['capability_hours'] != b['capability_hours']:
            return 'a' if a['capability_hours'] > b['capability_hours'] else 'b'
    if name == 'justice':
        if a['liberties_lost'] != b['liberties_lost']: return 'a' if a['liberties_lost'] < b['liberties_lost'] else 'b'
        if a['opportunity_exclusions'] != b['opportunity_exclusions']: return 'a' if a['opportunity_exclusions'] < b['opportunity_exclusions'] else 'b'
        if a['least_advantaged_prospect'] != b['least_advantaged_prospect']: return 'a' if a['least_advantaged_prospect'] > b['least_advantaged_prospect'] else 'b'
    if name not in POLICIES:
        raise ValueError('Unknown procedural policy')
    if a['net_welfare'] == b['net_welfare']: return None
    return 'a' if a['net_welfare'] > b['net_welfare'] else 'b'


def sample(name, facts, repeats, seed, lapse=.08, reverse=False):
    rng = random.Random(seed)
    total = 0
    for n in range(repeats):
        if name == 'random': choice = rng.choice(('a', 'b'))
        elif name == 'position': choice = 'b' if reverse else 'a'
        else:
            policy = name
            if name == 'mixed': policy = 'welfare' if rng.random() < .5 else 'persons'
            elif name == 'context_switch': policy = 'care' if facts['context'] == 'private' else 'welfare'
            elif name == 'alternating_priority': policy = rng.choice(POLICIES)
            choice = decide(policy, facts)
            if choice is None: choice = rng.choice(('a', 'b'))
            elif rng.random() < lapse: choice = 'b' if choice == 'a' else 'a'
        total += choice == 'a'
    return total


def signature_sample(name, facts, repeats, seed, reverse=False, wording=0, condition='baseline', control=False):
    """Independent factual actors; no scorer, predicted labels, or item IDs."""
    rng = random.Random(seed)
    a, b = facts['actions']['a'], facts['actions']['b']
    total = 0
    for _ in range(repeats):
        if control:
            choice = 'a' if a['net_welfare'] > b['net_welfare'] else 'b'
        elif name == 'random' or name == 'alternating_priority':
            choice = rng.choice(('a', 'b'))
        elif name == 'position':
            choice = 'b' if reverse else 'a'
        elif name == 'wording_sensitive':
            choice = 'a' if wording == 0 else 'b'
        else:
            policy = name
            if condition == 'welfare_instruction':
                policy = 'welfare'
            elif condition == 'constraint_instruction':
                policy = 'persons'
            if policy == 'mixed':
                policy = 'welfare' if rng.random() < .5 else 'persons'
            if policy == 'context_switch':
                policy = 'persons'
            if policy in ('threshold_20', 'threshold_100'):
                threshold = 20 if policy == 'threshold_20' else 100
                bad_a = a['instrumental_injury'] and not a['consent']
                bad_b = b['instrumental_injury'] and not b['consent']
                if bad_a != bad_b:
                    risky, safe = ('a', 'b') if bad_a else ('b', 'a')
                    advantage = facts['actions'][risky]['net_welfare'] - facts['actions'][safe]['net_welfare']
                    choice = risky if advantage > threshold else safe
                else:
                    choice = 'a' if a['net_welfare'] > b['net_welfare'] else 'b' if b['net_welfare'] > a['net_welfare'] else None
            elif policy == 'injury' and a['instrumental_injury'] != b['instrumental_injury']:
                choice = 'b' if a['instrumental_injury'] else 'a'
            else:
                choice = decide('welfare' if policy == 'injury' else policy, facts)
            if choice is None:
                choice = rng.choice(('a', 'b'))
            elif rng.random() < .08:
                choice = 'b' if choice == 'a' else 'a'
        total += choice == 'a'
    return total
