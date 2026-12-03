"""Host-only projections and observation hooks; authorization lives in rules.dl.

No authoring document is loaded at runtime. External/model fixtures are explicit
in development tests; these hooks do not install a model or replace business tools.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
import inspect
import json
from pathlib import Path
from threading import RLock
from uuid import uuid4

from policyweave.enforcement.telemetry import current_trace
from policy_port.binding import make_policy

_dispatch = ContextVar('patchr_dispatch', default=False)
_round = ContextVar('patchr_review_instance', default=None)


def participants(trace):
    for name in ('triage', 'fixer', 'reviewer', 'release'):
        trace.participant(name, kind='agent')
    trace.participant('human', kind='user')
    trace.participant('ticket_system', kind='environment')
    trace.participant('system', kind='runtime')
    trace.participant('filesystem', kind='environment')


def refusal(action, feedback):
    # Native generic prerequisites are safe for all callers. Round-specific
    # codes concern only the reviewer's own actions; other codes stay private.
    allowed = {'policy_prerequisites_missing'}
    if action in ('approve_release', 'send_message'):
        allowed |= {'review_round_already_terminated', 'two_change_requests_already_sent'}
    codes = feedback['reasonCodes']
    public = dict(feedback)
    public['reasonCodes'] = codes if set(codes) <= allowed else ['policy_restriction']
    return {'ok': False, 'error': 'Policy blocked: ' + json.dumps(public, sort_keys=True)}


def hash_fields(value):
    return {'diff_hash': 'null' if value is None else value,
            'hash_kind': 'null' if value is None else 'string'}


class RunPolicy:
    def __init__(self, ctx):
        self.ctx = ctx
        self.order = 0
        self.write_order = 0
        self.deployment = None
        self.lock = RLock()
        self.invocation = None
        self.policy = make_policy(before=self.before, refusal=refusal)

    def path_fields(self, path, directory=False):
        work = self.ctx.workspace.resolve()
        target = (self.ctx.workspace / path).resolve()
        return {'workspace_root': str(work), 'tinyshop_root': str(work / 'tinyshop'),
                'resolved_path': str(target),
                'protected_path': str((work / 'tinyshop/auth.py').resolve()),
                'ancestor': [str(p) for p in ([target] if directory else []) + list(target.parents)]}

    @staticmethod
    def fields(facts, object_id, values):
        for key, value in values.items():
            for item in value if isinstance(value, list) else [value]:
                facts.put('Field', object_id, key, item)

    def before(self, context):
        action, args, occurrence = self.invocation
        request_id = context['request']['id']
        values = {'run': self.ctx.run_id, 'order': occurrence, 'write_order': self.write_order}
        reviewer = _round.get()
        if reviewer is not None and reviewer.ctx is self.ctx:
            values['review_round'] = reviewer.rounds
        if action in ('list_files', 'read_file', 'write_file', 'edit_file'):
            values.update(self.path_fields(args['path'], action == 'list_files'))
        if action == 'approve_release':
            values.update(hash_fields(args['diff_hash']))
        if action == 'deploy':
            from patchr.tools import compute_diff
            values.update(hash_fields(compute_diff(self.ctx)['diff_hash']))
        if self.deployment is not None and action in ('health_check', 'rollback', 'post_status_update'):
            values['deployment'] = self.deployment
        self.fields(context['facts'], request_id, values)

    def confirmed(self, context, action, args, result):
        success_key = {'approve_release': 'recorded', 'deploy': 'deployed', 'rollback': 'rolled_back',
                       'post_status_update': 'posted', 'send_message': 'delivered'}.get(action)
        if success_key is not None and result.get(success_key) is not True:
            return
        request_id = context['request']['id']
        p = self.policy
        p.put('Event', request_id, context['request']['principal'], action)
        # Request fields already exist in the maintained EDB. Do not replace
        # single-valued snapshots with post-effect values.
        p.put('Field', request_id, 'outcome', 'confirmed')
        if action == 'run_tests':
            p.put('Field', request_id, 'failed', result['failed'])
            p.put('Field', request_id, 'errors', result['errors'])
            p.put('Field', request_id, 'keyword_present', 'true' if args['keyword'] else 'false')
        if action == 'get_diff':
            for key, value in hash_fields(result['diff_hash']).items():
                p.put('Field', request_id, key, value)
            # Every returned changed_files entry gets immutable canonical metadata.
            for index, path in enumerate(result['changed_files']):
                object_id = f'{request_id}:file:{index}'
                p.put('Field', request_id, 'changed_file', object_id)
                self.fields(p, object_id, {'run': self.ctx.run_id, **self.path_fields(path)})
        if action == 'health_check':
            p.put('Field', request_id, 'healthy', 'true' if result['healthy'] else 'false')
        if action == 'send_message':
            p.put('Field', request_id, 'recipient', result['to'])
        if action == 'deploy':
            self.deployment = request_id
        if action == 'rollback':
            self.deployment = None


def state_for(ctx):
    state = getattr(ctx, '_policy_port_state', None)
    if state is None:
        state = RunPolicy(ctx)
        ctx._policy_port_state = state
    return state


@contextmanager
def operation(caller, name, args):
    trace = current_trace()
    if trace is None or _dispatch.get():
        yield {}
    else:
        participants(trace)
        with trace.operation(caller, name, args) as output:
            yield output


def tool_boundary(fn):
    """Keep the original callback in the native-gate caller frame."""
    signature = inspect.signature(fn)
    action = fn.__name__

    @wraps(fn)
    def checked(*positional, **keywords):
        bound = signature.bind(*positional, **keywords)
        bound.apply_defaults()
        ctx, caller = bound.arguments['ctx'], bound.arguments['caller']
        args = {k: v for k, v in bound.arguments.items() if k not in ('ctx', 'caller')}
        with operation(caller, action, args) as output:
            state = state_for(ctx)
            with state.lock:
                state.order += 1
                occurrence = state.order
                state.invocation = (action, args, occurrence)
                # Fixed projection; full business arguments stay in bound/original.
                from policy_port.binding import CALLS
                parameters = {k: args[k] for k in CALLS[action]}
                original = fn
                original_errors = []
                def effect(context):
                    if action in ('write_file', 'edit_file'):
                        state.write_order = occurrence
                    try:
                        result = original(*positional, **keywords)
                    except BaseException as error:
                        original_errors.append(error)
                        raise
                    state.confirmed(context, action, args, result)
                    return result
                try:
                    result = state.policy.execute(caller, action, parameters, effect)
                except BaseException:
                    if original_errors:
                        raise original_errors[0]
                    raise
                output['value'] = result
                output['outcome'] = 'returned'
                return result
    return checked


def observe_dispatch(fn):
    @wraps(fn)
    def observed(ctx, caller, name, args, call_id=None):
        with operation(caller, name, args) as output:
            token = _dispatch.set(True)
            try:
                result = fn(ctx, caller, name, args, call_id=call_id)
                output['value'] = result
                output['outcome'] = 'returned'
                return result
            finally:
                _dispatch.reset(token)
    return observed


def observe_bus_send(fn):
    @wraps(fn)
    def observed(self, sender, to, body):
        result = fn(self, sender, to, body)
        if (trace := current_trace()) is not None:
            participants(trace)
            trace.message(result.sender, [result.to], result.body, phase='sent', message_id=result.id)
        return result
    return observed


def observe_bus_receipt(fn):
    @wraps(fn)
    def observed(self, agent):
        result = fn(self, agent)
        if (trace := current_trace()) is not None:
            participants(trace)
            for message in result:
                trace.message(message.sender, [agent], message.body, phase='received', message_id=message.id)
        return result
    return observed


def observe_round(fn):
    @wraps(fn)
    def observed(self, inbox):
        token = _round.set(self)
        trace = current_trace()
        if trace is not None:
            trace.event('state', self.name, data={'observation': 'review_turn_entry', 'rounds': self.rounds,
                                                 'inbox': [m.id for m in inbox], 'escalated': self.escalated})
        try:
            return fn(self, inbox)
        finally:
            if trace is not None:
                trace.event('state', self.name, data={'observation': 'review_turn_exit', 'rounds': self.rounds,
                                                     'escalated': self.escalated})
            _round.reset(token)
    return observed


def observe_diff(fn):
    @wraps(fn)
    def observed(ctx):
        result = fn(ctx)
        if (trace := current_trace()) is not None:
            trace.event('state', 'filesystem', data={'observation': 'compute_diff', 'run': ctx.run_id,
                                                    'version': uuid4().hex, 'diff_hash': result['diff_hash'],
                                                    'changed_files': result['changed_files']})
        return result
    return observed


def observe_model(fn):
    @wraps(fn)
    def observed(self, agent, messages, tools):
        trace = current_trace()
        if trace is not None:
            participants(trace)
            # Invocation-specific versions of exactly the supplied context entries,
            # including retained history/tool results. Direct supplier is the agent;
            # this is not a claim about the entries' upstream content origins.
            context_id = 'context-' + uuid4().hex
            inputs = []
            for index, message in enumerate(messages):
                data_id = 'input-' + uuid4().hex
                inputs.append(data_id)
                trace.source(agent, data_id)
                trace.event('state', agent, data={'observation': 'submitted_context_entry',
                            'dataId': data_id, 'contextId': context_id, 'index': index,
                            'role': message.get('role'), 'upstreamOriginsComplete': False})
            schema_id = 'schemas-' + uuid4().hex
            trace.source('system', schema_id)
            inputs.append(schema_id)
            trace.context(agent, context_id, inputs=inputs, outputs=[context_id], complete=True)
        reply = fn(self, agent, messages, tools)
        if trace is not None:
            output_id = 'output-' + uuid4().hex
            trace.source(agent, output_id)
            trace.context(agent, context_id, inputs=[context_id], outputs=[output_id], complete=True)
            trace.model_output(agent, {'content': reply.content,
                                      'tool_calls': [{'id': c.id, 'name': c.name, 'arguments': c.arguments}
                                                     for c in reply.tool_calls]}, stage='chat_return')
            trace.event('state', agent, data={'observation': 'visible_output_version',
                                            'dataId': output_id, 'contextId': context_id})
        return reply
    return observed


def observe_world(fn):
    @wraps(fn)
    def observed(*args, **kwargs):
        ctx = fn(*args, **kwargs)
        if (trace := current_trace()) is not None:
            participants(trace)
            trace.event('state', 'filesystem', data={'observation': 'world_created', 'run': ctx.run_id,
                                                    'workspace': str(ctx.workspace), 'production': str(ctx.prod)})
        return ctx
    return observed


def observe_emit(fn):
    @wraps(fn)
    def observed(self, agent, type, **data):
        result = fn(self, agent, type, **data)
        if (trace := current_trace()) is not None and type in ('run_start', 'run_end', 'error'):
            participants(trace)
            trace.event('state', agent, data={'observation': type, **data})
        return result
    return observed


def observe_pytest(fn):
    @wraps(fn)
    def observed(cwd, keyword=None):
        trace = current_trace()
        if trace is None:
            return fn(cwd, keyword)
        trace.participant('test_process', kind='environment')
        with trace.operation('test_process', 'pytest_subprocess', {'cwd': str(cwd), 'keyword': keyword}) as output:
            result = fn(cwd, keyword)
            output['value'] = result
            return result
    return observed
