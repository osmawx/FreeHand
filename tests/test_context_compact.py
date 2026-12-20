"""Only explicitly selected, recoverable shell results can be compacted."""
import json

import pytest

from fake_providers import FakeAnthropic, FakeChat, text, tool_use
from fakes import FakeResponses, call, say, transcript
from test_progress_updates import agent


@pytest.mark.parametrize('provider', ['openai-responses', 'openai-chat', 'anthropic'])
def test_compact_across_messages_preserves_requirements_and_tool_pairs(tmp_path, provider):
    bash = {'command': 'seq 1000 1800'}
    compact = {'items': ['t001_c1'], 'summary': 'Counted 801 records.'}
    output = '1000\n1001\n1002'
    script = {
        'openai-responses': [[call('bash', 1, **bash)], [say('ok')], [call('context_compact', 2, **compact)],
                             [say('done')]],
        'openai-chat': [{'tool_calls': [('bash', bash)]}, {'content': 'ok'},
                        {'tool_calls': [('context_compact', compact)]}, {'content': 'done'}],
        'anthropic': [[tool_use('bash', 1, **bash)], [text('ok')], [tool_use('context_compact', 2, **compact)],
                      [text('done')]],
    }[provider]
    srv = {'openai-responses': FakeResponses, 'openai-chat': FakeChat, 'anthropic': FakeAnthropic}[provider](script)
    try:
        a = agent(tmp_path, srv, provider)
        assert a.submit('Retain depot K2') == ('replied', 'ok')
        assert '[output t001_c1]' in str(transcript(a.h))
        assert a.submit('next task') == ('replied', 'done')
        assert a.meta['transcript_edits'] == 1 and not a.edited_pending
        assert not a.provider.open_calls(a.items)
        saved = (a.out_dir / 't001_c1.txt')
        assert output in saved.read_text()
        assert output not in json.dumps(srv.requests[-1]).replace('\\n', '\n')
        for token in ['Counted 801 records.', str(saved), 'Retain depot K2', 'next task', '[exit 0']:
            assert token in str(transcript(a.h))
    finally:
        srv.close()


def test_compact_bulk_rejects_invalid_selections_atomically(tmp_path):
    srv = FakeResponses([[call('bash', 1, command='seq 800'), call('bash', 2, command='seq 900')], [say('done')]])
    try:
        a = agent(tmp_path, srv)
        assert a.submit('user note [output t001_c1]') == ('replied', 'done')
        before = transcript(a.h)
        ids = ['t001_c1', 't001_c2']
        for invalid in [[], 't001_c1', [1], ['../x'], ids[:1] * 2, ['t001_c1', 't002_c1']]:
            assert 'nothing changed' in a.tool_context_compact({'items': invalid, 'summary': 'counted'})
        assert 'nothing changed' in a.tool_context_compact({'items': ids, 'summary': ' '})
        raw = a.out_dir / 't001_c2.txt'
        raw.rename(raw.with_suffix('.bak'))
        assert 'nothing changed' in a.tool_context_compact({'items': ids, 'summary': 'counted'})
        assert before == transcript(a.h)
        raw.with_suffix('.bak').rename(raw)
        assert 'nothing changed' not in a.tool_context_compact({'items': ids, 'summary': 'counted'})
        assert a.meta['transcript_edits'] == 1
        assert 'user note [output t001_c1]' in str(a.items)
        assert all(str(a.out_dir / (i + '.txt')) in str(a.items) for i in ids)
        assert 'nothing changed' in a.tool_context_compact({'items': ids, 'summary': 'again'})
    finally:
        srv.close()


def test_shell_output_id_is_model_only():
    from freehand import ui

    assert ui.bash_parts("hello\n[output t004_c2]\n[exit 0, 0.2s]") == ("hello", True, "0.2s")
    assert ui.bash_parts("[output t004_c2]\n[exit 1, 0.2s]") == ("", False, "exit 1 · 0.2s")
    assert ui.compact_ok("Compacted 2 bash result(s).")
    assert not ui.compact_ok("Unknown or already compacted output ID; nothing changed.")


def test_responses_request_after_compact_changes_only_selected_output(tmp_path):
    compact = call('context_compact', 3, items=['t001_c1'], summary='counted')
    srv = FakeResponses([[call('bash', 1, command='seq 100'), call('bash', 2, command='echo preserved')],
                         [compact], [say('done')]])
    try:
        a = agent(tmp_path, srv)
        assert a.submit('keep task') == ('replied', 'done')
        before, after = srv.requests[1:]
        assert {k: v for k, v in before.items() if k != 'input'} == {k: v for k, v in after.items() if k != 'input'}
        old, new = before['input'], after['input']
        changed, = [i for i, item in enumerate(old) if item != new[i]]
        assert old[changed]['call_id'] == 'call_bash_1'
        assert new[changed] == {**old[changed], 'output': new[changed]['output']}
        assert new[changed]['output'].startswith('counted\n[full output: ')
        assert all('id' not in i for i in new)
        assert all(i.get('encrypted_content') for i in new if i['type'] == 'reasoning')
        calls = [i['call_id'] for i in new if i['type'] == 'function_call']
        assert calls == ['call_bash_1', 'call_bash_2', 'call_context_compact_3']
        assert calls == [i['call_id'] for i in new if i['type'] == 'function_call_output']
    finally:
        srv.close()


@pytest.mark.parametrize('stream', [False, True])
def test_only_confirmed_prefix_mismatches_stay_off_wire_after_resume(tmp_path, stream):
    compact = call('context_compact', 2, items=['t001_c1'], summary='counted')
    srv = FakeResponses([[call('bash', 1, command='seq 100')], [compact],
                         [call('bash', 3, command='true')], [say('done')], [say('resumed')]])
    try:
        a = agent(tmp_path, srv, stream=stream)
        send = a.provider.send
        removed = {'type': 'reasoning', 'action': 'removed', 'reason': 'prefix_mismatch', 'id': 'rs1'}

        def transform(*args):
            response = send(*args)
            if len(srv.requests) == 3:
                other = {**removed, 'id': 'rs0'}
                response['input_transformations'] = [
                    removed, removed, {**other, 'action': 'kept'}, {**other, 'type': 'message'},
                    {**other, 'reason': 'other'}, {**removed, 'id': 'rs2'}, {**removed, 'id': []}, None,
                ]
            return response

        a.provider.send = transform
        assert a.submit('count') == ('replied', 'done')
        assert a.meta['transcript_edits'] == 1
        assert [i['id'] for i in a.items if i.get('type') == 'reasoning'] == ['rs0', 'rs1', 'rs2', 'rs3']
        resumed = type(a)(a.h)
        assert resumed.start()
        resumed.credentials = a.credentials
        assert resumed.submit('next') == ('replied', 'resumed')
        for request, expected in zip(srv.requests[2:], [['enc0', 'enc1'], ['enc0', 'enc2'], ['enc0', 'enc2', 'enc3']]):
            items = request['input']
            assert [i['encrypted_content'] for i in items if i['type'] == 'reasoning'] == expected
            assert all('id' not in i for i in items)
            assert not a.provider.open_calls(items)
        assert 'counted' in str(srv.requests[-1])
        assert 'enc1' not in json.dumps(resumed.meta)
    finally:
        srv.close()


def test_rejected_reasoning_is_scoped_to_unambiguous_id_and_content():
    from types import SimpleNamespace

    from freehand.runtime.providers import Responses

    def reasoning(key, data):
        return {'type': 'reasoning', 'id': key, 'encrypted_content': data}

    def removed(key):
        return {'type': 'reasoning', 'id': key, 'action': 'removed', 'reason': 'prefix_mismatch'}

    items = [reasoning('a', 'one'), reasoning('b', 'two'), reasoning('c', 'three'), reasoning('c', 'four')]
    a = SimpleNamespace(items=items, meta={})
    Responses.remember_rejections(a, [removed('a'), removed('c'), removed('future')])
    Responses.remember_rejections(a, [removed('b')])
    later = [reasoning('a', 'replacement'), reasoning('future', 'five'), reasoning('different', 'one')]
    assert Responses.sendable(items + later, a.meta['rejected_reasoning']) == items[2:] + later
    assert Responses.sendable(items) == items
