import test from 'node:test';
import assert from 'node:assert/strict';
import { rowsFromChains, chainsFromRows, describeHandoffs } from './handoff-editor.mjs';

const STORED = [{
  slot: 7,
  profile: '',
  steps: [
    { position: 'One Last Thing', at_item: 'One Last Thing' }],
}];

test('⭐ rows and chains round-trip', () => {
  assert.deepEqual(chainsFromRows(rowsFromChains(STORED)), STORED);
});

test('⭐ rows for one slot and rule set are one chain, in order', () => {
  const chains = chainsFromRows([
    {
      slot: '4', profile: 'special', position: 'Drama 1', at_item: 'Scene 1',
    },
    {
      slot: '4', profile: 'special', position: 'Drama 2', at_item: 'Scene 2',
    },
    {
      slot: '4', profile: '', position: 'Host', at_item: 'Close',
    },
  ]);
  assert.equal(chains.length, 2);
  assert.deepEqual(chains[0].steps.map((s) => s.position), ['Drama 1', 'Drama 2']);
});

test('⛔ an incomplete row is dropped, never guessed at', () => {
  assert.deepEqual(chainsFromRows([
    { slot: '', position: 'A', at_item: 'B' },
    { slot: '3', position: '', at_item: 'B' },
    { slot: '3', position: 'A', at_item: ' ' },
    { slot: '0', position: 'A', at_item: 'B' },
  ]), []);
});

test('the rail line counts steps', () => {
  assert.equal(describeHandoffs([]), 'No handoffs');
  assert.equal(describeHandoffs(STORED), '1 handoff');
});

test('⛔ the Live pane owns the handoffs key, so a save is allowed to send it', async () => {
  const { ownerOf } = await import('./pco-sections.mjs');
  assert.equal(ownerOf('handoffs'), 'pco-live');
});
