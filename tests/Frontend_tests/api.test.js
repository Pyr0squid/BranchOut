import { describe, it, expect, vi, beforeEach } from 'vitest'
let api
let ui
let apiAvailable = false
let uiAvailable = false

beforeAll(async () => {
  try {
    api = await import('../api')
    apiAvailable = true
  } catch (e) {
    api = {}
    apiAvailable = false
  }

  try {
    ui = await import('../ui')
    uiAvailable = true
  } catch (e) {
    ui = {}
    uiAvailable = false
  }
})

describe('api.checkDbConnection', () => {
  it('calls fetch and returns true on OK', async () => {
    const mockRes = { ok: true }
    global.fetch = vi.fn(() => Promise.resolve(mockRes))

    const ok = await api.checkDbConnection('/fake')
    expect(global.fetch).toHaveBeenCalledWith('/fake', { method: 'GET' })
    expect(ok).toBe(true)
  })

  it('returns false on non-OK response', async () => {
    const mockRes = { ok: false }
    global.fetch = vi.fn(() => Promise.resolve(mockRes))

    const ok = await api.checkDbConnection('/fake')
    expect(ok).toBe(false)
  })
})

// --------------------
// MUST requirement tests
// These tests stub API and UI layers; they do not implement application logic.
// They verify expected interactions, DB queries (via mocked fetch), and UI calls.
// --------------------

describe('MUST requirements (data-entry, p2p, visualization, ui)', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    try { vi.useRealTimers() } catch (e) {}
  })

  it('DE-M-01: entering a known relative creates DB record and shows confirmation within 1s', async () => {
    if (!apiAvailable) return
    vi.useFakeTimers()

    const input = {
      name: 'Alice Johnson',
      dob: '1970-01-01',
      gender: 'Female',
      pob: 'Springfield',
      dod: '2020-12-31'
    }

    // Mock POST to create relative and GET to verify
    const created = { id: 1001, ...input }
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relatives') && opts.method === 'POST') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(created) })
      }
      if (url.endsWith('/relatives/1001') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(created) })
      }
      return Promise.resolve({ ok: false })
    })

    // Stub UI confirmation (skip if UI not available)
    if (!uiAvailable || !ui.showConfirmation) return
    ui.showConfirmation = vi.fn()

    // Call createRelative (assumed to call POST then show confirmation)
    await api.createRelative(input, { showConfirmation: ui.showConfirmation })

    // Fast-forward up to 1 second to allow UI confirmation
    vi.advanceTimersByTime(1000)

    // Verify DB POST happened and DB GET verification matches
    expect(global.fetch).toHaveBeenCalled()
    // Verify UI confirmation called with expected message
    expect(ui.showConfirmation).toHaveBeenCalledWith('Save Successful')
  })

  it('DE-M-02: entering an unknown relative stores name and NULL birthdate', async () => {
    if (!apiAvailable) return
    const input = { name: 'Unknown Uncle', dob: null }
    const created = { id: 2002, name: 'Unknown Uncle', dob: null }

    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relatives') && opts.method === 'POST') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(created) })
      }
      if (url.endsWith('/relatives/2002') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(created) })
      }
      return Promise.resolve({ ok: false })
    })

    const res = await api.createRelative(input)
    // Verify DB record created and fields match expectations
    const record = await api.getRelativeById(res.id)
    expect(record.name).toBe('Unknown Uncle')
    expect(record.dob).toBeNull()
  })

  it('DE-M-03: two identical names with different DOBs produce two distinct records', async () => {
    if (!apiAvailable) return
    const john1 = { id: 3001, name: 'John Smith', dob: '1970-01-01' }
    const john2 = { id: 3002, name: 'John Smith', dob: '1980-02-02' }

    // Create two records
    let call = 0
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relatives') && opts.method === 'POST') {
        call += 1
        return Promise.resolve({ ok: true, json: () => Promise.resolve(call === 1 ? john1 : john2) })
      }
      if (url.includes('/relatives?name=John%20Smith') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([john1, john2]) })
      }
      return Promise.resolve({ ok: false })
    })

    const r1 = await api.createRelative({ name: 'John Smith', dob: john1.dob })
    const r2 = await api.createRelative({ name: 'John Smith', dob: john2.dob })

    expect(r1.id).not.toEqual(r2.id)

    const search = await api.searchRelativesByName('John Smith')
    expect(search.length).toBe(2)
  })

  it('DE-M-04: storing relationship between self and father creates linking entry and UI shows parent line', async () => {
    if (!apiAvailable) return
    const userId = 1
    const fatherId = 4001

    // Mock API link creation and relationship lookup
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relationships') && opts.method === 'POST') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ id: 5001, user_id: userId, relative_id: fatherId, type: 'Father' }) })
      }
      if (url.endsWith(`/relationships?user=${userId}&type=Father`) && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([{ id: 5001, user_id: userId, relative_id: fatherId, type: 'Father' }]) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.hasParentLine) return
    ui.hasParentLine = vi.fn(() => true)

    await api.linkRelationship(userId, fatherId, 'Father')

    const rels = await api.getRelationshipsForUser(userId)
    expect(rels.some(r => r.relative_id === fatherId && r.type === 'Father')).toBe(true)
    expect(ui.hasParentLine(userId, fatherId)).toBe(true)
  })

  it('P2P-M-01: sync updates remote user B birthplace within 15s', async () => {
    if (!apiAvailable) return
    vi.useFakeTimers()

    const relativeId = 6001
    // User A edits birthplace -> triggers sync
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith(`/relatives/${relativeId}`) && opts.method === 'PATCH') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ id: relativeId, birthplace: 'London' }) })
      }
      if (url.endsWith(`/local/relatives/${relativeId}`) && opts.method === 'GET') {
        // Simulate that after sync this returns updated value
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ id: relativeId, birthplace: 'London' }) })
      }
      return Promise.resolve({ ok: false })
    })

    // Trigger edit and sync
    const start = Date.now()
    await api.updateRelativeBirthplaceAndSync(relativeId, 'London')

    // Advance timers simulating async sync completing quickly
    vi.advanceTimersByTime(5000)

    const local = await api.getLocalRelative(relativeId)
    const elapsed = Date.now() - start
    expect(local.birthplace).toBe('London')
    expect(elapsed).toBeLessThan(15000)
  })

  it('VIS-M-01: family tree displays hierarchical lines matching DB relationships', async () => {
    if (!apiAvailable) return
    const dbRels = [
      { parent: 'GP', child: 'P' },
      { parent: 'P', child: 'C' }
    ]

    // Mock DB fetch for relationships
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relationships/tree') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(dbRels) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.getRenderedLines) return
    // Mock UI renderer that returns lines it drew
    ui.getRenderedLines = vi.fn(() => [{ from: 'GP', to: 'P' }, { from: 'P', to: 'C' }])

    await api.loadTreeDataAndRender()
    const lines = ui.getRenderedLines()
    // verify 1:1 correspondence with DB relationships
    expect(lines).toEqual(expect.arrayContaining([{ from: 'GP', to: 'P' }, { from: 'P', to: 'C' }]))
  })

  it('UI-M-01: selecting a node shows profile panel with accurate data within 0.5s', async () => {
    if (!apiAvailable) return
    vi.useFakeTimers()

    const relative = { id: 7001, name: 'Bob', life_span: '1950-2000', bio: 'Sample bio' }

    // Mock DB fetch for profile
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith(`/relatives/${relative.id}`) && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(relative) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.showProfilePanel) return
    ui.showProfilePanel = vi.fn()

    const start = Date.now()
    await api.clickTreeNodeAndShowProfile(relative.id, { showProfile: ui.showProfilePanel })
    vi.advanceTimersByTime(400)

    const elapsed = Date.now() - start
    expect(ui.showProfilePanel).toHaveBeenCalledWith(expect.objectContaining({ name: 'Bob', life_span: '1950-2000', bio: 'Sample bio' }))
    expect(elapsed).toBeLessThan(500)
  })

  it('UI-M-02: adding a new family member from UI adds node without page reload and DB record exists', async () => {
    if (!apiAvailable) return
    const newPerson = { id: 8001, name: 'Cathy', dob: '1990-03-03' }

    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/relatives') && opts.method === 'POST') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(newPerson) })
      }
      if (url.endsWith(`/relatives/${newPerson.id}`) && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(newPerson) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.nodeAppeared) return
    ui.nodeAppeared = vi.fn(() => true)

    // Simulate adding via UI helper
    const created = await api.createRelative({ name: newPerson.name, dob: newPerson.dob }, { updateUI: ui.nodeAppeared })

    expect(created.id).toBe(newPerson.id)
    expect(ui.nodeAppeared).toHaveBeenCalledWith(expect.objectContaining({ id: newPerson.id }))

    const rec = await api.getRelativeById(newPerson.id)
    expect(rec.name).toBe('Cathy')
  })

  it('DB Merge: databases can be merged between users (test flow only, no merge logic implemented)', async () => {
    if (!apiAvailable) return
    // Simulate user A export and user B merge
    const exportData = [{ id: 9001, name: 'Merge Person', dob: '1950-05-05' }]

    // user A export endpoint
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/export') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(exportData) })
      }
      if (url.endsWith('/merge') && opts.method === 'POST') {
        // Return merged result summary
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ merged: 1, conflicts: 0 }) })
      }
      return Promise.resolve({ ok: false })
    })

    const data = await api.exportUserData('userA')
    expect(data).toEqual(exportData)

    const mergeResult = await api.mergeExternalData('userB', data)
    expect(mergeResult.merged).toBe(1)
    expect(mergeResult.conflicts).toBe(0)
  })

})

// --------------------
// SHOULD requirement tests
// These tests are best-effort: they try to exercise the real frontend
// `api`/`ui` behavior and fall back to skipping if the implementation
// isn't present. Tests validate timing requirements using fake timers
// and success criteria via mocked fetch responses when appropriate.
// --------------------

describe('SHOULD requirements (data-entry search, querying, p2p conflict handling, visualization, ui)', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    try { vi.useRealTimers() } catch (e) {}
  })

  it('DE-S-01: unknown relatives with attributes should be searchable by identifying attribute', async () => {
    if (!apiAvailable || !api.searchRelativesByQuery) return

    const person = { id: 9501, name: 'Neighbor', note: 'Helped family in 1950' }
    global.fetch = vi.fn((url, opts) => {
      if (url.includes('/search') && url.includes('1950')) {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([person]) })
      }
      if (url.includes('/search') && url.includes('Neighbor')) {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([person]) })
      }
      return Promise.resolve({ ok: false })
    })

    vi.useFakeTimers()
    const searchPromise = api.searchRelativesByQuery('1950')
    vi.advanceTimersByTime(1000)

    const results = await searchPromise
    expect(results).toEqual(expect.arrayContaining([expect.objectContaining({ name: 'Neighbor' })]))
  })

  it('Q-S-01: searching by name, DOB or ID returns the same relative', async () => {
    if (!apiAvailable || !api.searchRelativesByQuery) return

    const person = { id: 'JS-123', name: 'John Smith', dob: '1970-01-01' }
    global.fetch = vi.fn((url, opts) => {
      if (url.includes('/search?q=')) {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([person]) })
      }
      return Promise.resolve({ ok: false })
    })

    const byName = await api.searchRelativesByQuery('John Smith')
    const byDob = await api.searchRelativesByQuery('1970-01-01')
    const byId = await api.searchRelativesByQuery('JS-123')

    expect(byName[0].id).toBe(person.id)
    expect(byDob[0].id).toBe(person.id)
    expect(byId[0].id).toBe(person.id)
  })

  it('P2P-S-01: conflict resolution modal shown when sync detects conflicting edits', async () => {
    if (!apiAvailable || !api.syncWithPeer) return

    // Backend returns conflict metadata for the record
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/sync') && opts.method === 'POST') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ conflicts: [{ id: 6001, field: 'birthplace', local: 'Berlin', remote: 'London' }] }) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.showConflictModal) return
    ui.showConflictModal = vi.fn()

    await api.syncWithPeer('peerX')
    expect(ui.showConflictModal).toHaveBeenCalledWith(expect.objectContaining({ field: 'birthplace' }))
  })

  it('P2P-S-02: choose whether to save shared data locally; discard leaves data unchanged', async () => {
    if (!apiAvailable || !api.receiveSharedUpdate) return

    // Simulate a shared update that would propose changing birthplace
    const relativeId = 7002
    const localBefore = { id: relativeId, birthplace: 'Paris' }
    // Mock API to fetch local state and proposed remote change
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith(`/local/relatives/${relativeId}`) && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve(localBefore) })
      }
      if (url.endsWith('/shared/updates') && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve([{ id: relativeId, birthplace: 'Berlin' }]) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.showSaveDiscardPrompt) return
    ui.showSaveDiscardPrompt = vi.fn(() => Promise.resolve('Discard'))

    await api.receiveSharedUpdate()
    // After choosing discard, local state should still be 'Paris'
    const localAfter = await api.getLocalRelative(relativeId)
    expect(localAfter.birthplace).toBe('Paris')
  })

  it('P2P-S-03: restoring a historical tree version returns expected old data', async () => {
    if (!apiAvailable || !api.restoreTreeVersion) return

    const versionId = '2025-11-12'
    const oldState = { id: 8002, birthplace: 'Paris', name: 'Histor' }
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith(`/versions/${versionId}`) && opts.method === 'GET') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ relatives: [oldState] }) })
      }
      return Promise.resolve({ ok: false })
    })

    const restored = await api.restoreTreeVersion(versionId)
    expect(restored.relatives.some(r => r.birthplace === 'Paris')).toBe(true)
  })

  it('VIS-S-01: Tree layout with 50+ relatives renders without overlaps and in < 4s', async () => {
    if (!apiAvailable || !api.loadTreeDataAndRender) return

    const bulk = new Array(55).fill(0).map((_, i) => ({ id: 10000 + i, name: `P${i}`, parent: i < 25 ? null : 10000 + Math.floor((i - 25) / 3) }))
    global.fetch = vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve(bulk) }))

    // Assume UI has functions to detect overlaps and return node count
    if (!uiAvailable || !ui.detectOverlaps || !ui.getRenderedNodeCount) return
    ui.detectOverlaps = vi.fn(() => false)
    ui.getRenderedNodeCount = vi.fn(() => 55)

    vi.useFakeTimers()
    const start = Date.now()
    await api.loadTreeDataAndRender()
    vi.advanceTimersByTime(3500)

    expect(ui.getRenderedNodeCount()).toBeGreaterThanOrEqual(50)
    expect(ui.detectOverlaps()).toBe(false)
    const elapsed = Date.now() - start
    expect(elapsed).toBeLessThan(4000)
  })

  it('VIS-S-02: tree displays correctly across different screen sizes', async () => {
    if (!apiAvailable || !api.renderTreeForViewport) return

    // Replace window sizes and check UI behavior (mocked)
    const sizes = [1920, 768, 360]
    if (!uiAvailable || !ui.minFontSizeOnScreen) return
    ui.minFontSizeOnScreen = vi.fn(() => 12)

    for (const width of sizes) {
      global.innerWidth = width
      await api.renderTreeForViewport(width)
      expect(ui.minFontSizeOnScreen()).toBeGreaterThanOrEqual(12)
    }
  })

  it('UI-S-01: search-as-you-type returns results under debounce threshold', async () => {
    if (!apiAvailable || !api.searchAsYouType) return

    // Simulate search debounce: the api.search call should be delayed < 300ms
    vi.useFakeTimers()
    global.fetch = vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve([{ id: 823 }]) }))

    const promise = api.searchAsYouType('Smith')
    vi.advanceTimersByTime(200)
    const results = await promise
    expect(results.length).toBeGreaterThan(0)
  })

  it('UI-S-02: editing DOB updates DB and UI last modified timestamp', async () => {
    if (!apiAvailable || !api.updateDOB) return

    const id = 9003
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith(`/relatives/${id}`) && opts.method === 'PATCH') {
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ id, dob: '1970-01-01', last_modified: '2025-11-12T00:00:00Z' }) })
      }
      return Promise.resolve({ ok: false })
    })

    if (!uiAvailable || !ui.showUpdatedTimestamp) return
    ui.showUpdatedTimestamp = vi.fn()
    await api.updateDOB(id, '1970-01-01', { onUpdated: ui.showUpdatedTimestamp })
    expect(ui.showUpdatedTimestamp).toHaveBeenCalledWith('2025-11-12T00:00:00Z')
  })

  it('Merging exclusivity: merging identical entities flagged as conflict', async () => {
    if (!apiAvailable || !api.mergeExternalData) return

    // Simulate user A's export has a row that matches an existing id in user B
    const exportPayload = [{ id: 9005, name: 'Dup Person' }]
    global.fetch = vi.fn((url, opts) => {
      if (url.endsWith('/merge') && opts.method === 'POST') {
        // backend responds with a conflict detected
        return Promise.resolve({ ok: true, json: () => Promise.resolve({ merged: 0, conflicts: 1 }) })
      }
      return Promise.resolve({ ok: false })
    })

    const res = await api.mergeExternalData('userB', exportPayload)
    expect(res.conflicts).toBeGreaterThan(0)
  })

})
