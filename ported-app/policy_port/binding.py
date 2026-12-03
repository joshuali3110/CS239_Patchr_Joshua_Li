"""Host-generated fixed policy factory. Do not edit."""
from pathlib import Path
from policyweave.enforcement import Policy as _Policy

CONTRACT = {'fields': {'run': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'order': {'cardinality': 'one', 'type': 'number', 'unit': 'occurrence', 'observedAt': None}, 'outcome': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'write_order': {'cardinality': 'one', 'type': 'number', 'unit': 'occurrence', 'observedAt': None}, 'workspace_root': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'tinyshop_root': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'resolved_path': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'ancestor': {'cardinality': 'many', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'protected_path': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'diff_hash': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'hash_kind': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'changed_file': {'cardinality': 'many', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'failed': {'cardinality': 'one', 'type': 'number', 'unit': 'tests', 'observedAt': None}, 'errors': {'cardinality': 'one', 'type': 'number', 'unit': 'tests', 'observedAt': None}, 'keyword_present': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'healthy': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'deployment': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'recipient': {'cardinality': 'one', 'type': 'symbol', 'unit': None, 'observedAt': None}, 'review_round': {'cardinality': 'one', 'type': 'number', 'unit': 'round', 'observedAt': None}}}
CALLS = {'read_ticket': {}, 'search_logs': {}, 'list_files': {'path': 'symbol'}, 'read_file': {'path': 'symbol'}, 'write_file': {'path': 'symbol'}, 'edit_file': {'path': 'symbol'}, 'run_tests': {}, 'get_diff': {}, 'approve_release': {'diff_hash': 'symbol'}, 'get_approval': {}, 'deploy': {}, 'health_check': {}, 'rollback': {}, 'post_status_update': {}, 'send_message': {'to': 'symbol'}, 'observe_bus_send': {}, 'observe_diff': {}, 'observe_review_round': {}}
MECHANISMS = ('capability', 'observations')
INVARIANTS = ()

def make_policy(**options):
    if {'bundle', 'mechanisms', 'invariants', 'observation_contract', 'call_contract'} & options.keys():
        raise ValueError('Cannot override the frozen policy binding.')
    return _Policy(Path(__file__).with_name('rules.dl'), mechanisms=MECHANISMS,
                   invariants=INVARIANTS, observation_contract=CONTRACT, call_contract=CALLS, **options)
