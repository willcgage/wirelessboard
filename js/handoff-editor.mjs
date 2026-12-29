/**
 * Mic handoffs (#122): the rows an administrator writes, and the stored shape.
 *
 * ⭐ One row is one step: "slot 7, under rule set X, goes to position P when
 * Live reaches item I". Rows for the same slot and rule set are one chain, in
 * the order written. The server (`py/pco_handoffs.py`) owns what a chain
 * *means*; this file only turns rows into the stored list and back.
 *
 * ⛔ Explicit, never guessed: there is no "any free mic" row.
 */

/** Stored chains -> editor rows, one per step. */
export function rowsFromChains(chains) {
  const rows = [];
  (Array.isArray(chains) ? chains : []).forEach((chain) => {
    if (!chain || typeof chain !== 'object') return;
    (Array.isArray(chain.steps) ? chain.steps : []).forEach((step) => {
      rows.push({
        slot: String(chain.slot ?? ''),
        profile: String(chain.profile || ''),
        position: String((step && step.position) || ''),
        at_item: String((step && step.at_item) || ''),
      });
    });
  });
  return rows;
}

/** Editor rows -> stored chains. Incomplete rows are dropped, not guessed at. */
export function chainsFromRows(rows) {
  const chains = [];
  const byKey = new Map();
  (Array.isArray(rows) ? rows : []).forEach((row) => {
    const slot = Number.parseInt(String((row && row.slot) || '').trim(), 10);
    const position = String((row && row.position) || '').trim();
    const atItem = String((row && row.at_item) || '').trim();
    if (!Number.isFinite(slot) || slot < 1 || !position || !atItem) return;
    const profile = String((row && row.profile) || '').trim();
    const key = `${slot}\u0000${profile}`;
    let chain = byKey.get(key);
    if (!chain) {
      chain = { slot, profile, steps: [] };
      byKey.set(key, chain);
      chains.push(chain);
    }
    chain.steps.push({ position, at_item: atItem });
  });
  return chains;
}

/** One line for the rail: "1 handoff" / "3 handoffs" / "No handoffs". */
export function describeHandoffs(chains) {
  const steps = rowsFromChains(chains).length;
  if (!steps) return 'No handoffs';
  return steps === 1 ? '1 handoff' : `${steps} handoffs`;
}
